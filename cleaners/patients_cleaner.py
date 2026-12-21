
"""
Patients dataset cleaner.

Purpose:
Apply documented, dataset-specific transformations
to raw patient data.

Transformations:
1. Convert BIRTHDATE and DEATHDATE to datetime.
2. Standardise Massachusetts ZIP codes to five-character text.
3. Preserve legitimate missing values.
4. Preserve all original records and columns.

No records are automatically deleted or imputed.
"""

import pandas as pd


def _parse_date_column(df: pd.DataFrame, column: str) -> None:
    """Convert a date column while detecting invalid non-missing values."""

    original = df[column]

    parsed = pd.to_datetime(
        original,
        errors="coerce"
    )

    invalid = original.notna() & parsed.isna()

    if invalid.any():
        examples = original[invalid].head(5).tolist()
        raise ValueError(
            f"Invalid values found in {column}: {examples}"
        )

    df[column] = parsed


def _format_zip_code(value):
    """
    Standardise numeric Massachusetts ZIP codes to five characters.

    Examples:
        1013   -> 01013
        2143.0 -> 02143
        02143  -> 02143

    Missing values remain missing.
    """

    if pd.isna(value):
        return pd.NA

    zip_text = str(value).strip()

    if zip_text == "":
        return pd.NA

    # Remove the decimal suffix introduced by numeric CSV loading.
    if zip_text.endswith(".0") and zip_text[:-2].isdigit():
        zip_text = zip_text[:-2]

    # Restore leading zeros for numeric ZIP codes of up to 5 digits.
    if zip_text.isdigit() and len(zip_text) <= 5:
        return zip_text.zfill(5)

    # Preserve other representations rather than truncating them.
    return zip_text


def clean_patients(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardise the Patients dataset.

    Parameters
    ----------
    df : pandas.DataFrame
        Raw Patients dataset.

    Returns
    -------
    pandas.DataFrame
        Cleaned copy of the Patients dataset.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    required_columns = [
        "Id",
        "BIRTHDATE",
        "DEATHDATE",
        "ZIP"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Work on a copy to protect the raw dataset.
    cleaned = df.copy()

    # Convert date columns.
    for column in ["BIRTHDATE", "DEATHDATE"]:
        _parse_date_column(cleaned, column)

    # Standardise ZIP codes and retain them as text.
    cleaned["ZIP"] = (
        cleaned["ZIP"]
        .map(_format_zip_code)
        .astype("string")
    )

    return cleaned
