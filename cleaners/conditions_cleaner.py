
"""
Conditions dataset cleaner.

Purpose:
Prepare condition records for healthcare analysis.

Transformations:
1. Convert START and STOP to UTC-aware datetimes.
2. Preserve missing STOP dates.
3. Convert patient and encounter identifiers to text.
4. Convert condition codes to text without forcing a fixed length.
5. Preserve condition descriptions.
6. Preserve all original records.

No records are automatically deleted or imputed.
"""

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


def clean_conditions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardise the Conditions dataset.

    Parameters
    ----------
    df : pandas.DataFrame
        Raw Conditions dataset.

    Returns
    -------
    pandas.DataFrame
        Cleaned copy of the Conditions dataset.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    required_columns = [
        "START",
        "STOP",
        "PATIENT",
        "ENCOUNTER",
        "CODE",
        "DESCRIPTION"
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

    # Work on a copy to protect raw data.
    cleaned = df.copy()

    # Convert date columns to UTC-aware datetimes.
    for column in ["START", "STOP"]:
        _parse_datetime_utc(cleaned, column)

    # Preserve identifiers and codes as text.
    text_columns = [
        "PATIENT",
        "ENCOUNTER",
        "CODE",
        "DESCRIPTION"
    ]

    for column in text_columns:
        cleaned[column] = cleaned[column].astype("string")

    # Missing STOP dates remain missing.
    # No automatic imputation or record deletion.

    return cleaned
