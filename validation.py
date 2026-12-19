"""Data quality profiling and post-clean validation."""
import pandas as pd

from . import config


def profile(df: pd.DataFrame) -> dict:
    return {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_by_column": {c: int(n) for c, n in df.isna().sum().items() if n > 0},
    }


def validate_clean(df: pd.DataFrame) -> dict:
    """Return check name -> True/False. All should be True after cleaning."""
    checks = {
        "no_duplicate_rows": not df.duplicated().any(),
        "no_missing_values_in_core_columns": not df[config.CATEGORICAL_COLS + config.NUMERIC_COLS].isna().any().any(),
        "gender_standardized": df["gender"].isin(["Male", "Female", "Other", "Unknown"]).all(),
        "discharge_not_before_admission": not (df["discharge_date"] < df["admission_date"]).any(),
        "no_direct_identifiers": "name" not in df.columns,
    }
    for col, (lo, hi) in config.VALID_RANGES.items():
        if col in df.columns:
            checks[f"{col}_in_range"] = bool(df[col].between(lo, hi).all())
    return {k: bool(v) for k, v in checks.items()}
