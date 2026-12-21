
"""
Reusable data profiling module.

Purpose:
Inspect a pandas DataFrame and produce a column-level
summary of data types, missing values and distinct values.
"""

import pandas as pd


def create_profile(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate a reusable data quality profile for a DataFrame.

    Parameters
    ----------
    df : pandas.DataFrame
        Dataset to profile.

    Returns
    -------
    pandas.DataFrame
        Summary containing data type, non-missing values,
        missing values and distinct values for each column.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    summary = pd.DataFrame({
        "Data_Type": df.dtypes.astype(str),
        "Non_Missing_Values": df.count(),
        "Missing_Values": df.isnull().sum(),
        "Distinct_Values": df.nunique()
    })

    summary.index.name = "Column"

    return summary.sort_values(
        by="Missing_Values",
        ascending=False
    )


def dataset_overview(df: pd.DataFrame) -> dict:
    """
    Return general dataset information.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    return {
        "Rows": df.shape[0],
        "Columns": df.shape[1],
        "Total_Cells": df.size,
        "Duplicate_Rows": int(df.duplicated().sum()),
        "Total_Missing_Values": int(df.isnull().sum().sum()),
        "Memory_Usage_MB": round(
            df.memory_usage(deep=True).sum() / (1024 ** 2), 2
        )
    }
