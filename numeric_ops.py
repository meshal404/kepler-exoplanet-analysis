
from __future__ import annotations

import numpy as np
import pandas as pd


def to_matrix(df: pd.DataFrame, cols: list[str]) -> np.ndarray:
    """Return a numeric matrix: rows are objects and columns are selected features."""
    if df is None or df.empty:
        raise ValueError("Cannot build a feature matrix from an empty DataFrame.")
    if not cols:
        raise ValueError("At least one feature column must be selected.")

    missing = set(cols) - set(df.columns)
    if missing:
        raise ValueError(f"Missing feature column(s): {', '.join(sorted(missing))}")

    matrix = df.loc[:, cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    if not np.isfinite(matrix).all():
        raise ValueError(
            "Feature matrix contains NaN or infinite values. Clean or select complete rows first."
        )
    return matrix


def standardize(X: np.ndarray) -> np.ndarray:
    """Compute column-wise z-scores using vectorized NumPy operations."""
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or X.size == 0:
        raise ValueError("X must be a non-empty two-dimensional array.")
    if not np.isfinite(X).all():
        raise ValueError("X contains NaN or infinite values.")

    means = X.mean(axis=0)
    stds = X.std(axis=0)
    if np.any(stds == 0):
        raise ValueError("Cannot standardize a constant column (standard deviation is zero).")
    return (X - means) / stds


def group_mean_difference(
    X: np.ndarray,
    labels,
    group_a: str,
    group_b: str,
) -> np.ndarray:
    """Return column-wise mean(group_a) - mean(group_b), without row loops."""
    X = np.asarray(X, dtype=float)
    labels = np.asarray(labels)

    if X.ndim != 2 or X.size == 0:
        raise ValueError("X must be a non-empty two-dimensional array.")
    if labels.ndim != 1 or labels.size != X.shape[0]:
        raise ValueError("labels must contain exactly one label per row of X.")
    if not np.isfinite(X).all():
        raise ValueError("X contains NaN or infinite values.")

    mask_a = labels == group_a
    mask_b = labels == group_b
    if not mask_a.any() or not mask_b.any():
        raise ValueError("Both requested groups must be present.")

    return X[mask_a].mean(axis=0) - X[mask_b].mean(axis=0)


def correlation_matrix(X: np.ndarray, cols: list[str]) -> np.ndarray:
    """Compute a feature correlation matrix after validating the input."""
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or X.size == 0:
        raise ValueError("X must be a non-empty two-dimensional array.")
    if X.shape[1] != len(cols):
        raise ValueError("The number of column labels must match X.shape[1].")
    if not np.isfinite(X).all():
        raise ValueError("Correlation input contains NaN or infinite values.")
    if np.any(np.std(X, axis=0) == 0):
        raise ValueError("Correlation is undefined for constant columns.")

    # np.corrcoef expects variables in rows when rowvar=True.
    return np.corrcoef(X, rowvar=False)
