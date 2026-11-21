import os
import sys

import numpy as np
import pandas as pd

from data_loader import COLUMN_INFO, DEFAULT_PATH, load_data, validate_columns


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------


# SET: The only labels that koi_disposition may contain. 
VALID_LABELS = {"CONFIRMED", "CANDIDATE", "FALSE POSITIVE"}

# LIST: The signal features used for the main comparison.
CORE_FEATURES = ["koi_period", "koi_duration", "koi_depth", "koi_model_snr", "koi_prad", "koi_impact"]

# Columns that are category, not numbers.
_NON_NUMERIC = {"kepoi_name", "koi_disposition", "koi_tce_delivname"}
NUMERIC_COLUMNS = [c for c in COLUMN_INFO if c not in _NON_NUMERIC]

# Columns whose values must be strictly greater than zero (physical quantities).
POSITIVE_COLUMNS = ["koi_period", "koi_duration", "koi_depth", "koi_prad",
                    "koi_model_snr", "koi_teq", "koi_insol", "koi_steff", "koi_srad"]

RADIUS_BINS = [0, 1.25, 2.0, 6.0, np.inf]
RADIUS_LABELS = ["Earth-size", "Super-Earth", "Neptune-size", "Jupiter-size"]


# ---------------------------------------------------------------------------
# 1. Quality report (looks only, changes nothing)
# ---------------------------------------------------------------------------

# Returns only the entries of a dict whose count is greater than zero
def _nonzero(counts):
    return {name: n for name, n in counts.items() if n > 0}


# Check missing values, duplicates, labels, data types and numeric ranges.
def quality_report(df):
    present = [c for c in COLUMN_INFO if c in df.columns]
    numeric = {c: pd.to_numeric(df[c], errors="coerce") for c in NUMERIC_COLUMNS if c in df.columns}
    labels  = df["koi_disposition"].astype(str).str.strip().str.upper()

    report = {
        "rows": len(df),
        "missing_by_column": _nonzero(df[present].isna().sum().to_dict()),
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_ids": int(df["kepoi_name"].duplicated().sum()) if "kepoi_name" in df.columns else 0,
        "invalid_labels": int((~labels.isin(VALID_LABELS)).sum()),
        "label_counts": labels.value_counts().to_dict(),

        "non_numeric_values": _nonzero({c: int((numeric[c].isna() & df[c].notna()).sum())for c in numeric}),

        "non_positive_values": _nonzero({c: int((numeric[c] <= 0).sum()) for c in POSITIVE_COLUMNS if c in numeric}),
        "negative_impact": int((numeric["koi_impact"] < 0).sum()) if "koi_impact" in numeric else 0,
        "ranges": {c: (float(s.min()), float(s.max())) for c, s in numeric.items()},
    }

    print("=== Quality Report ===")
    print(f"Rows: {report['rows']}")
    print(f"Duplicate rows: {report['duplicate_rows']} | duplicate KOI names: {report['duplicate_ids']}")
    print(f"Label counts: {report['label_counts']} | invalid labels: {report['invalid_labels']}")
    print(f"Missing values per column: {report['missing_by_column'] or 'none'}")
    print(f"Non-numeric values in numeric columns: {report['non_numeric_values'] or 'none'}")
    print(f"Zero/negative values in positive-only columns: {report['non_positive_values'] or 'none'}")
    print(f"Negative impact parameters: {report['negative_impact']}")
    print("Ranges (min, max):")
    for name, (low, high) in report["ranges"].items():
        print(f"  {name:<16} {low:>14.4g} {high:>14.4g}   {COLUMN_INFO[name]['unit']}")
    return report


# ---------------------------------------------------------------------------
# 2. Cleaning 
# ---------------------------------------------------------------------------


# Clean the DataFrame and record what changed. (In 7 Steps)
def clean_data(df, core_features=CORE_FEATURES):
    log = {"rows_before": len(df), "columns_before": df.shape[1]}

    # Step 1: Keep documented columns only
    keep = [c for c in COLUMN_INFO if c in df.columns]
    df = df[keep].copy()
    log["columns_after"] = len(keep)

    # Step 2: Tidy the labels
    df["koi_disposition"] = df["koi_disposition"].astype(str).str.strip().str.upper()
    log["class_counts_before"] = df["koi_disposition"].value_counts().to_dict()

    # Step 3: non_numeric text in numeric columns -> Convert it to missing.
    converted_count = 0
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            converted = pd.to_numeric(df[col], errors="coerce")
            converted_count += int((converted.isna() & df[col].notna()).sum())
            df[col] = converted
    log["non_numeric_set_to_missing"] = converted_count

    # Step 4: Removing invalid labels
    ok_label = df["koi_disposition"].isin(VALID_LABELS)
    log["removed_invalid_label"] = int((~ok_label).sum())
    df = df[ok_label]

    # Step 5: Removing duplicates
    before = len(df)
    df = df.drop_duplicates(subset="kepoi_name", keep="first")
    log["removed_duplicates"] = before - len(df)

    # Step 6: Impossible values
    impossible = pd.Series(False, index=df.index)
    for col in POSITIVE_COLUMNS:
        if col in df.columns:
            impossible = impossible | (df[col] <= 0)
    if "koi_impact" in df.columns:
        impossible = impossible | (df["koi_impact"] < 0)
    log["removed_impossible_values"] = int(impossible.sum())
    df = df[~impossible]

    # Step 7: Missing core features
    cols = [c for c in core_features if c in df.columns]
    missing_any = df[cols].isna().any(axis=1)
    log["removed_missing_core"] = int(missing_any.sum())
    df = df[~missing_any]

    log["rows_after"] = len(df)
    log["rows_removed_total"] = log["rows_before"] - log["rows_after"]
    log["class_counts_after"] = df["koi_disposition"].value_counts().to_dict()

    print("=== Cleaning log ===")
    print(f"Rows: {log['rows_before']} -> {log['rows_after']} "
          f"({log['rows_removed_total']} removed) | columns: {log['columns_before']} -> {log['columns_after']}")
    print(f"  non-numeric values set to missing: {log['non_numeric_set_to_missing']}")
    print(f"  removed (invalid label):        {log['removed_invalid_label']}")
    print(f"  removed (duplicate KOI name):   {log['removed_duplicates']}")
    print(f"  removed (impossible values):    {log['removed_impossible_values']}")
    print(f"  removed (missing core feature): {log['removed_missing_core']}")
    print(f"  class counts before: {log['class_counts_before']}")
    print(f"  class counts after:  {log['class_counts_after']}")
    if len(df) == 0:
        print("WARNING: no rows are left after cleaning. Check the data and the rules.")
 
    return df.reset_index(drop=True), log


# ---------------------------------------------------------------------------
# 3. Derived attributes
# ---------------------------------------------------------------------------


#Add derived attributes and return a new DataFrame.
def add_derived_columns(df):
    df = df.copy()

    positive_radius = df["koi_prad"].where(df["koi_prad"] > 0)
    df["log_prad"] = np.log10(positive_radius)

    valid_snr = df["koi_model_snr"].where(df["koi_model_snr"] > 0)
    df["depth_per_snr"] = df["koi_depth"] / valid_snr
    df["radius_class"] = pd.cut(df["koi_prad"], bins=RADIUS_BINS, labels=RADIUS_LABELS).astype("object")

    return df


# ---------------------------------------------------------------------------
# 4. Filtering and grouped summaries
# ---------------------------------------------------------------------------


# Keep only rows whose koi_disposition is in 'labels'
def filter_dispositions(df, labels):
    if "koi_disposition" not in df.columns:
        print("Error: column 'koi_disposition' is missing")
        return df.iloc[0:0]

    result = df[df["koi_disposition"].isin(set(labels))]
    if result.empty:
        print(f"No rows match the labels {sorted(set(labels))}")
    return result

# Count, mean, median and standard deviation of 'cols' for each group in 'by'
def grouped_summary(df, by, cols):
    if df.empty:
        print("Cannot summarise: The DataFrame is empty.")
        return pd.DataFrame()
    
    missing = [c for c in [by] + list(cols) if c not in df.columns]

    if missing:
        print(f"Cannot summarize: Missing columns {missing}")
        return pd.DataFrame()

    grouped = df.groupby(by)
    summary = grouped[list(cols)].agg(["count", "mean", "median", "std"])
    summary.columns = [f"{col}_{stat}" for col, stat in summary.columns] # flatten names
    summary.insert(0, "n_rows", grouped.size())
    return summary.reset_index()


# ---------------------------------------------------------------------------
# 5. Saving
# ---------------------------------------------------------------------------


# Write the DataFrame to a CSV file
def save_clean(df, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")


# Outputs are saved only for the real dataset, so test data never overwrites them
if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH
    raw = load_data(path)
 
    if raw is not None and not validate_columns(raw):
        quality_report(raw)
        cleaned, change_log = clean_data(raw)
        cleaned = add_derived_columns(cleaned)
 
        two_classes = filter_dispositions(cleaned, {"CONFIRMED", "FALSE POSITIVE"})
        summary = grouped_summary(two_classes, "koi_disposition", CORE_FEATURES)
        print(summary.T)
 
        if path == DEFAULT_PATH:
            save_clean(cleaned, os.path.join("outputs", "cleaned_data.csv"))
            save_clean(summary, os.path.join("outputs", "summary_results.csv"))
        else:
            print("Custom file used: outputs were NOT saved.")