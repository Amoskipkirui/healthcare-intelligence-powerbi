
"""
Reusable data validation module.

Purpose:
Run common data quality checks on pandas DataFrames.

Checks included:
- Key uniqueness
- Missing required values
- Duplicate records
- Date validity
- Date chronology
- Parent-child relationship integrity
"""

import pandas as pd


def _require_columns(df, columns):
    """Ensure all requested columns exist in the DataFrame."""

    missing = [column for column in columns if column not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def check_key_quality(df, column_name):
    """
    Check whether a column is suitable as a unique key.
    """

    _require_columns(df, [column_name])

    missing = df[column_name].isna().sum()
    duplicates = df[column_name].duplicated().sum()
    distinct = df[column_name].nunique()

    return pd.Series({
        "Missing_Values": missing,
        "Duplicate_Values": duplicates,
        "Distinct_Values": distinct,
        "Is_Unique_Key": missing == 0 and duplicates == 0
    })


def check_missing_values(df, required_columns):
    """
    Check missing values in required columns.
    """

    _require_columns(df, required_columns)

    missing = df[required_columns].isnull().sum()

    return pd.DataFrame({
        "Missing_Values": missing,
        "Passed": missing == 0
    })


def check_duplicates(df, subset=None):
    """
    Identify duplicate records.

    subset=None checks complete rows.
    A column or list of columns checks duplicates by key.
    """

    if subset is not None:
        columns = [subset] if isinstance(subset, str) else subset
        _require_columns(df, columns)

    duplicate_mask = df.duplicated(subset=subset)
    all_duplicate_rows = df.duplicated(
        subset=subset,
        keep=False
    )

    return pd.Series({
        "Duplicate_Occurrences": duplicate_mask.sum(),
        "Rows_Involved": all_duplicate_rows.sum(),
        "Passed": not duplicate_mask.any()
    })


def check_date_validity(df, date_column, reference_date=None):
    """
    Check missing, invalid and future dates.

    Timestamps are normalised to UTC before comparison.
    A reference date is optional.
    """

    _require_columns(df, [date_column])

    original_dates = df[date_column]

    parsed_dates = pd.to_datetime(
        original_dates,
        errors="coerce",
        utc=True
    )

    invalid_dates = (
        original_dates.notna() & parsed_dates.isna()
    )

    future_dates = pd.Series(False, index=df.index)

    if reference_date is not None:

        reference_date = pd.Timestamp(reference_date)

        if reference_date.tzinfo is None:
            reference_date = reference_date.tz_localize("UTC")
        else:
            reference_date = reference_date.tz_convert("UTC")

        future_dates = (
            parsed_dates.notna()
            & (parsed_dates > reference_date)
        )

    return pd.Series({
        "Missing_Values": original_dates.isna().sum(),
        "Invalid_Dates": invalid_dates.sum(),
        "Future_Dates": future_dates.sum(),
        "Earliest_Date": parsed_dates.min(),
        "Latest_Date": parsed_dates.max(),
        "Passed": (
            invalid_dates.sum() == 0
            and future_dates.sum() == 0
        )
    })


def check_date_order(df, start_date_column, end_date_column):
    """
    Check that end dates do not occur before start dates.

    Rows with missing or unparseable dates are excluded
    from this comparison and should be checked separately.
    """

    _require_columns(
        df,
        [start_date_column, end_date_column]
    )

    start_dates = pd.to_datetime(
        df[start_date_column],
        errors="coerce",
        utc=True
    )

    end_dates = pd.to_datetime(
        df[end_date_column],
        errors="coerce",
        utc=True
    )

    comparable = start_dates.notna() & end_dates.notna()

    invalid_order = (
        comparable & (end_dates < start_dates)
    )

    return pd.Series({
        "Rows_Checked": comparable.sum(),
        "Invalid_Date_Order": invalid_order.sum(),
        "Passed": not invalid_order.any()
    })


def check_relationship(
    parent_df,
    child_df,
    parent_key,
    foreign_key,
    allow_missing=False
):
    """
    Validate a parent-child relationship.

    Example:
    Patients[Id] -> Encounters[PATIENT]

    Checks:
    - Parent key missing values
    - Parent key duplicates
    - Child foreign key missing values
    - Unmatched foreign key references
    """

    _require_columns(parent_df, [parent_key])
    _require_columns(child_df, [foreign_key])

    parent_missing = parent_df[parent_key].isna().sum()

    parent_duplicates = (
        parent_df[parent_key].duplicated().sum()
    )

    foreign_missing = child_df[foreign_key].isna().sum()

    unmatched = (
        child_df[foreign_key].notna()
        & ~child_df[foreign_key].isin(
            parent_df[parent_key].dropna()
        )
    )

    unmatched_count = unmatched.sum()

    passed = (
        parent_missing == 0
        and parent_duplicates == 0
        and unmatched_count == 0
        and (allow_missing or foreign_missing == 0)
    )

    return pd.Series({
        "Parent_Key_Missing": parent_missing,
        "Parent_Key_Duplicates": parent_duplicates,
        "Missing_Foreign_Keys": foreign_missing,
        "Unmatched_Foreign_Keys": unmatched_count,
        "Passed": passed
    })
