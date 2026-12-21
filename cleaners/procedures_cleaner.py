
"""
Procedures dataset cleaner.

Purpose:
Prepare procedure records for healthcare analytics.

Transformations:
1. Convert DATE to UTC-aware datetime.
2. Preserve patient and encounter identifiers as text.
3. Preserve procedure codes and descriptions as text.
4. Convert REASONCODE into nullable integer-backed text.
5. Keep BASE_COST numeric.
6. Preserve missing reason codes and descriptions.
7. Preserve all original records.

No records are automatically deleted or imputed.
"""

import pandas as pd


def _parse_datetime_utc(df: pd.DataFrame, column: str) -> None:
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


def _convert_reason_code(df: pd.DataFrame) -> None:
    """
    Convert numeric-looking reason codes to nullable integers,
    then store them as text.

    Missing values remain missing.
    Fractional and non-numeric values are rejected.
    """

    original = df["REASONCODE"]

    numeric = pd.to_numeric(
        original,
        errors="coerce"
    )

    invalid = original.notna() & numeric.isna()

    if invalid.any():
        examples = original[invalid].head(5).tolist()
        raise ValueError(
            f"Invalid REASONCODE values: {examples}"
        )

    fractional = numeric.notna() & (numeric % 1 != 0)

    if fractional.any():
        examples = original[fractional].head(5).tolist()
        raise ValueError(
            f"Non-integer REASONCODE values: {examples}"
        )

    df["REASONCODE"] = (
        numeric.astype("Int64")
        .astype("string")
    )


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


def clean_procedures(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardise the Procedures dataset.

    Parameters
    ----------
    df : pandas.DataFrame
        Raw Procedures dataset.

    Returns
    -------
    pandas.DataFrame
        Cleaned copy of the Procedures dataset.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    required_columns = [
        "DATE",
        "PATIENT",
        "ENCOUNTER",
        "CODE",
        "DESCRIPTION",
        "BASE_COST",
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

    # Convert procedure date to UTC-aware datetime.
    _parse_datetime_utc(cleaned, "DATE")

    # Preserve identifiers and descriptions as text.
    text_columns = [
        "PATIENT",
        "ENCOUNTER",
        "CODE",
        "DESCRIPTION",
        "REASONDESCRIPTION"
    ]

    for column in text_columns:
        cleaned[column] = cleaned[column].astype("string")

    # Standardise reason codes.
    _convert_reason_code(cleaned)

    # Keep procedure base cost numeric.
    _validate_numeric_column(cleaned, "BASE_COST")

    return cleaned
