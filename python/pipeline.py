
"""
Reusable data preparation pipeline.

Workflow:
1. Load raw CSV data.
2. Generate a raw data profile.
3. Apply a dataset-specific cleaner.
4. Run configured validation checks.
5. Save validation results.
6. Save the cleaned dataset only when checks pass.

The pipeline does not invent cleaning rules.
Each dataset must have its own cleaner.
"""

from pathlib import Path
from typing import Callable, Mapping, Any

import pandas as pd

from python.profiling import create_profile, dataset_overview


def _check_result_passed(result: Any) -> bool:
    """Extract the pass/fail status from validation results."""

    if isinstance(result, pd.DataFrame):
        if "Passed" not in result.columns:
            raise ValueError(
                "Validation DataFrame must contain a Passed column."
            )

        return bool(result["Passed"].fillna(False).astype(bool).all())

    if isinstance(result, pd.Series):
        if "Passed" in result.index:
            return bool(result["Passed"])

        if "Is_Unique_Key" in result.index:
            return bool(result["Is_Unique_Key"])

        raise ValueError(
            "Validation Series must contain Passed or Is_Unique_Key."
        )

    if isinstance(result, bool):
        return result

    raise TypeError(
        "Validation functions must return a Series, "
        "DataFrame or boolean."
    )


def run_csv_pipeline(
    input_path: str | Path,
    output_path: str | Path,
    cleaner: Callable | None,
    validation_checks: Mapping[str, Callable],
    profile_dir: str | Path = "reports/data_profiling",
    read_csv_kwargs: dict | None = None
) -> dict:
    """
    Run a reusable CSV preparation pipeline.

    Parameters
    ----------
    input_path:
        Location of the raw CSV file.

    output_path:
        Destination for the cleaned CSV file.

    cleaner:
        Dataset-specific function that accepts and returns a DataFrame.

    validation_checks:
        Dictionary of named validation functions.
        Each function must accept a DataFrame.

    profile_dir:
        Directory for raw profiles, cleaned profiles
        and validation reports.

    read_csv_kwargs:
        Optional arguments passed to pandas.read_csv().
        Useful for defining identifier data types.

    Returns
    -------
    dict:
        Pipeline execution summary.
    """

    input_path = Path(input_path)
    output_path = Path(output_path)
    profile_dir = Path(profile_dir)

    if not input_path.is_file():
        raise FileNotFoundError(
            f"Raw dataset not found: {input_path}"
        )

    if cleaner is None or not callable(cleaner):
        raise ValueError(
            "Provide a dataset-specific cleaner function."
        )

    if not validation_checks:
        raise ValueError(
            "Provide at least one validation check."
        )

    profile_dir.mkdir(parents=True, exist_ok=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    dataset_name = input_path.stem

    # 1. Load raw data without modifying the source.
    raw_df = pd.read_csv(
        input_path,
        **(read_csv_kwargs or {})
    )

    if raw_df.empty:
        raise ValueError("The raw dataset contains no records.")

    # 2. Profile the raw dataset.
    raw_profile = create_profile(raw_df)

    raw_profile.to_csv(
        profile_dir / f"{dataset_name}_raw_profile.csv"
    )

    overview = dataset_overview(raw_df)

    pd.DataFrame([overview]).to_csv(
        profile_dir / f"{dataset_name}_overview.csv",
        index=False
    )

    # 3. Apply dataset-specific cleaning.
    cleaned_df = cleaner(raw_df.copy())

    if not isinstance(cleaned_df, pd.DataFrame):
        raise TypeError(
            "Cleaner must return a pandas DataFrame."
        )

    # 4. Run all configured validation checks.
    validation_results = []
    all_passed = True

    for check_name, check_function in validation_checks.items():

        if not callable(check_function):
            raise TypeError(
                f"Validation check '{check_name}' is not callable."
            )

        result = check_function(cleaned_df)
        passed = _check_result_passed(result)

        all_passed = all_passed and passed

        validation_results.append({
            "Check": check_name,
            "Passed": passed,
            "Details": str(result.to_dict())
            if isinstance(result, (pd.Series, pd.DataFrame))
            else str(result)
        })

    validation_report = pd.DataFrame(validation_results)

    validation_report.to_csv(
        profile_dir / f"{dataset_name}_validation_report.csv",
        index=False
    )

    # 5. Stop if any validation check fails.
    if not all_passed:
        raise RuntimeError(
            "Pipeline validation failed. "
            "Review the validation report before saving."
        )

    # 6. Save the clean profile and prepared dataset.
    clean_profile = create_profile(cleaned_df)

    clean_profile.to_csv(
        profile_dir / f"{dataset_name}_clean_profile.csv"
    )

    cleaned_df.to_csv(
        output_path,
        index=False
    )

    return {
        "Dataset": dataset_name,
        "Raw_Rows": len(raw_df),
        "Cleaned_Rows": len(cleaned_df),
        "Validation_Checks": len(validation_results),
        "All_Validations_Passed": all_passed,
        "Output_Path": str(output_path)
    }
