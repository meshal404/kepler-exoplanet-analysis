
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd


@dataclass
class AnalysisTask:
    """Base class for an analysis task."""

    title: str

    def run(self, data: pd.DataFrame):
        """Run the task on a DataFrame."""
        raise NotImplementedError("Subclasses must implement run(data).")

    def __str__(self) -> str:
        return self.title


class CategorySummary(AnalysisTask):
    """Summarize row counts and a numeric feature for each category."""

    def __init__(
        self,
        title: str = "Category summary",
        category_col: str = "koi_disposition",
        feature_col: str = "koi_prad",
    ):
        super().__init__(title)
        self.category_col = category_col
        self.feature_col = feature_col

    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        if data is None or data.empty:
            raise ValueError("Cannot summarize an empty dataset.")

        missing = {self.category_col, self.feature_col} - set(data.columns)
        if missing:
            raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")

        summary = (
            data.groupby(self.category_col, dropna=False)[self.feature_col]
            .agg(count="count", median="median")
            .reset_index()
        )
        return summary


class GroupComparison(AnalysisTask):
    """Compare a numeric feature between two disposition groups."""

    def __init__(
        self,
        title: str = "Confirmed vs false-positive comparison",
        feature_col: str = "koi_model_snr",
        group_col: str = "koi_disposition",
        group_a: str = "CONFIRMED",
        group_b: str = "FALSE POSITIVE",
    ):
        super().__init__(title)
        self.feature_col = feature_col
        self.group_col = group_col
        self.group_a = group_a
        self.group_b = group_b

    def run(self, data: pd.DataFrame) -> dict:
        if data is None or data.empty:
            raise ValueError("Cannot compare groups in an empty dataset.")

        missing = {self.feature_col, self.group_col} - set(data.columns)
        if missing:
            raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")

        values_a = pd.to_numeric(
            data.loc[data[self.group_col] == self.group_a, self.feature_col],
            errors="coerce",
        ).dropna().to_numpy(dtype=float)
        values_b = pd.to_numeric(
            data.loc[data[self.group_col] == self.group_b, self.feature_col],
            errors="coerce",
        ).dropna().to_numpy(dtype=float)

        if values_a.size == 0 or values_b.size == 0:
            raise ValueError(
                f"Both groups must contain valid values for {self.feature_col!r}."
            )

        mean_a = float(np.mean(values_a))
        mean_b = float(np.mean(values_b))
        median_a = float(np.median(values_a))
        median_b = float(np.median(values_b))

        # Cohen's d uses the pooled sample standard deviation.
        if values_a.size > 1 and values_b.size > 1:
            dof = values_a.size + values_b.size - 2
            pooled_variance = (
                (values_a.size - 1) * np.var(values_a, ddof=1)
                + (values_b.size - 1) * np.var(values_b, ddof=1)
            ) / dof
            pooled_std = float(np.sqrt(pooled_variance))
        else:
            pooled_std = 0.0

        effect_size = (
            float((mean_a - mean_b) / pooled_std) if pooled_std > 0 else float("nan")
        )

        return {
            "feature": self.feature_col,
            "group_a": self.group_a,
            "group_b": self.group_b,
            "count_a": int(values_a.size),
            "count_b": int(values_b.size),
            "mean_a": mean_a,
            "mean_b": mean_b,
            "median_a": median_a,
            "median_b": median_b,
            "mean_difference_a_minus_b": mean_a - mean_b,
            "cohens_d": effect_size,
        }


def run_all(tasks: Iterable[AnalysisTask], data: pd.DataFrame) -> dict:
    """Run each task through its shared interface and return title-to-result mapping."""
    results = {}
    for task in tasks:
        results[task.title] = task.run(data)
    return results
