
"""
Encounters dataset cleaner.

Purpose:
Prepare raw healthcare encounter records for analysis.

Transformations:
1. Convert START and STOP to UTC-aware datetimes.
2. Standardise identifiers and code fields as text.
3. Preserve missing reason codes and descriptions.
4. Validate numeric financial columns.
5. Preserve all rows and original business values.

No records are automatically deleted or imputed.
"""

from datetime import datetime
import math
import re

import numpy as np
import pandas as pd


def _parse_datetime_utc(
    df: pd.DataFrame,
    column: str
) -> None:
    """Convert a date column to UTC-aware datetime."""

    original = df[column]

    parsed = pd.to_datetime(
        original,
        errors="coerce",
        utc=True
    )

    invalid = original.notna() & parsed.isna()

    if invalid.any():
        examples = original[invalid].head(5).tolist()
        raise ValueError(
            f"Invalid datetime values in {column}: {examples}"
        )

    df[column] = parsed


def _normalise_code(value):
    """
    Convert numeric-looking codes to text without a .0 suffix.

    Missing values remain missing.
    Existing leading zeros in text values are preserved.
    """

    if pd.isna(value):
        return pd.NA

    if isinstance(value, (int, np.integer)):
        return str(int(value))

    if isinstance(value, (float, np.floating)):
        if math.isfinite(value) and value.is_integer():
            return str(int(value))

    code = str(value).strip()

    if code == "":
        return pd.NA

    if re.fullmatch(r"[+-]?\d+\.0+", code):
        code = code.split(".")[0]

    return code


def _validate_numeric_column(
    df: pd.DataFrame,
    column: str
) -> None:
    """Convert a numeric column and reject invalid non-missing values."""

    original = df[column]

    numeric = pd.to_numeric(
        original,
        errors="coerce"
    )

    invalid = original.notna() & numeric.isna()

    if invalid.any():
        examples = original[invalid].head(5).tolist()
        raise ValueError(
            f"Invalid numeric values in {column}: {examples}"
        )

    df[column] = numeric


def clean_encounters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardise the Encounters dataset.

    Parameters
    ----------
    df : pandas.DataFrame
        Raw Encounters dataset.

    Returns
    -------
    pandas.DataFrame
        Cleaned copy of the Encounters dataset.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    required_columns = [
        "Id",
        "START",
        "STOP",
        "PATIENT",
        "ORGANIZATION",
        "PROVIDER",
        "PAYER",
        "ENCOUNTERCLASS",
        "CODE",
        "DESCRIPTION",
        "BASE_ENCOUNTER_COST",
        "TOTAL_CLAIM_COST",
        "PAYER_COVERAGE",
        "REASONCODE",
        "REASONDESCRIPTION"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Protect the original raw dataset.
    cleaned = df.copy()

    # Convert timestamps consistently to UTC.
    for column in ["START", "STOP"]:
        _parse_datetime_utc(cleaned, column)

    # Preserve identifiers and descriptive fields as text.
    text_columns = [
        "Id",
        "PATIENT",
        "ORGANIZATION",
        "PROVIDER",
        "PAYER",
        "ENCOUNTERCLASS",
        "DESCRIPTION",
        "REASONDESCRIPTION"
    ]

    for column in text_columns:
        cleaned[column] = cleaned[column].astype("string")

    # Standardise codes while preserving missing values.
    for column in ["CODE", "REASONCODE"]:
        cleaned[column] = (
            cleaned[column]
            .map(_normalise_code)
            .astype("string")
        )

    # Keep financial fields numeric.
    numeric_columns = [
        "BASE_ENCOUNTER_COST",
        "TOTAL_CLAIM_COST",
        "PAYER_COVERAGE"
    ]

    for column in numeric_columns:
        _validate_numeric_column(cleaned, column)

    return cleaned
