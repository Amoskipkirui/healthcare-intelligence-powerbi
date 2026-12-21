
"""
Healthcare Intelligence pipeline runner.

Runs the four dataset-specific cleaners using the
reusable profiling, validation and pipeline modules.

Expected raw files:
data/raw/patients.csv
data/raw/encounters.csv
data/raw/conditions.csv
data/raw/procedures.csv

Run from the repository root:
python -m python.run_pipeline
"""

from pathlib import Path

import pandas as pd

from python.pipeline import run_csv_pipeline
from python.profiling import dataset_overview
from python.validation import (
    check_key_quality,
    check_duplicates,
    check_date_validity,
    check_date_order,
    check_relationship,
)

from python.cleaners.patients_cleaner import clean_patients
from python.cleaners.encounters_cleaner import clean_encounters
from python.cleaners.conditions_cleaner import clean_conditions
from python.cleaners.procedures_cleaner import clean_procedures


# ---------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
REPORT_DIR = PROJECT_ROOT / "reports" / "data_profiling"


# ---------------------------------------------------------
# ADDITIONAL REUSABLE VALIDATION CHECKS
# ---------------------------------------------------------

def check_nonnegative(df, column):
    """Check that a numeric column contains no negative values."""

    numeric = pd.to_numeric(df[column], errors="coerce")

    invalid = df[column].notna() & numeric.isna()
    negative = numeric.lt(0).fillna(False)

    return pd.Series({
        "Invalid_Values": int(invalid.sum()),
        "Negative_Values": int(negative.sum()),
        "Passed": not (invalid | negative).any()
    })


def check_missingness_alignment(df):
    """Check that reason code and reason description are missing together."""

    code_missing = df["REASONCODE"].isna()
    description_missing = df["REASONDESCRIPTION"].isna()

    mismatches = code_missing ^ description_missing

    return pd.Series({
        "Missing_Reason_Codes": int(code_missing.sum()),
        "Missing_Reason_Descriptions": int(
            description_missing.sum()
        ),
        "Mismatched_Missingness": int(mismatches.sum()),
        "Passed": not mismatches.any()
    })


def check_coverage_limit(df):
    """Check that payer coverage does not exceed total claim cost."""

    comparable = (
        df["PAYER_COVERAGE"].notna()
        & df["TOTAL_CLAIM_COST"].notna()
    )

    violations = (
        comparable
        & (
            df["PAYER_COVERAGE"]
            > df["TOTAL_CLAIM_COST"]
        )
    )

    return pd.Series({
        "Rows_Checked": int(comparable.sum()),
        "Coverage_Exceeds_Claim": int(violations.sum()),
        "Passed": not violations.any()
    })


# ---------------------------------------------------------
# DATASET PIPELINE CONFIGURATION
# ---------------------------------------------------------

PIPELINES = [
    {
        "name": "patients",
        "input": RAW_DIR / "patients.csv",
        "output": CLEANED_DIR / "patients_clean.csv",
        "cleaner": clean_patients,
        "checks": {
            "patient_id_quality": lambda df:
                check_key_quality(df, "Id"),
            "complete_duplicates": lambda df:
                check_duplicates(df),
            "birth_date_validity": lambda df:
                check_date_validity(df, "BIRTHDATE"),
            "death_date_validity": lambda df:
                check_date_validity(df, "DEATHDATE"),
            "birth_death_date_order": lambda df:
                check_date_order(
                    df, "BIRTHDATE", "DEATHDATE"
                ),
        },
    },
    {
        "name": "encounters",
        "input": RAW_DIR / "encounters.csv",
        "output": CLEANED_DIR / "encounters_clean.csv",
        "cleaner": clean_encounters,
        "checks": {
            "encounter_id_quality": lambda df:
                check_key_quality(df, "Id"),
            "complete_duplicates": lambda df:
                check_duplicates(df),
            "start_date_validity": lambda df:
                check_date_validity(df, "START"),
            "stop_date_validity": lambda df:
                check_date_validity(df, "STOP"),
            "date_order": lambda df:
                check_date_order(df, "START", "STOP"),
            "base_cost_nonnegative": lambda df:
                check_nonnegative(df, "BASE_ENCOUNTER_COST"),
            "claim_cost_nonnegative": lambda df:
                check_nonnegative(df, "TOTAL_CLAIM_COST"),
            "payer_coverage_nonnegative": lambda df:
                check_nonnegative(df, "PAYER_COVERAGE"),
            "payer_coverage_limit": check_coverage_limit,
            "reason_missingness_alignment":
                check_missingness_alignment,
        },
    },
    {
        "name": "conditions",
        "input": RAW_DIR / "conditions.csv",
        "output": CLEANED_DIR / "conditions_clean.csv",
        "cleaner": clean_conditions,
        "checks": {
            "complete_duplicates": lambda df:
                check_duplicates(df),
            "start_date_validity": lambda df:
                check_date_validity(df, "START"),
            "stop_date_validity": lambda df:
                check_date_validity(df, "STOP"),
            "date_order": lambda df:
                check_date_order(df, "START", "STOP"),
        },
    },
    {
        "name": "procedures",
        "input": RAW_DIR / "procedures.csv",
        "output": CLEANED_DIR / "procedures_clean.csv",
        "cleaner": clean_procedures,
        "checks": {
            "complete_duplicates": lambda df:
                check_duplicates(df),
            "procedure_date_validity": lambda df:
                check_date_validity(df, "DATE"),
            "base_cost_nonnegative": lambda df:
                check_nonnegative(df, "BASE_COST"),
            "reason_missingness_alignment":
                check_missingness_alignment,
        },
    },
]


# ---------------------------------------------------------
# RUN ALL FOUR DATASET PIPELINES
# ---------------------------------------------------------

def run_all_pipelines():
    """Run each cleaner and save its validation reports."""

    summaries = []

    for config in PIPELINES:

        print(f"\nProcessing: {config['name']}")

        summary = run_csv_pipeline(
            input_path=config["input"],
            output_path=config["output"],
            cleaner=config["cleaner"],
            validation_checks=config["checks"],
            profile_dir=REPORT_DIR,
        )

        summaries.append(summary)
        print(summary)

    # Save a combined pipeline summary.
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    summary_df = pd.DataFrame(summaries)

    summary_df.to_csv(
        REPORT_DIR / "pipeline_summary.csv",
        index=False
    )

    return summary_df


# ---------------------------------------------------------
# CROSS-DATASET RELATIONSHIP VALIDATION
# ---------------------------------------------------------

def validate_dataset_relationships():
    """
    Check patient and encounter references across
    the four cleaned datasets.
    """

    patients = pd.read_csv(
        CLEANED_DIR / "patients_clean.csv",
        dtype={"Id": "string"}
    )

    encounters = pd.read_csv(
        CLEANED_DIR / "encounters_clean.csv",
        dtype={
            "Id": "string",
            "PATIENT": "string"
        }
    )

    conditions = pd.read_csv(
        CLEANED_DIR / "conditions_clean.csv",
        dtype={
            "PATIENT": "string",
            "ENCOUNTER": "string"
        }
    )

    procedures = pd.read_csv(
        CLEANED_DIR / "procedures_clean.csv",
        dtype={
            "PATIENT": "string",
            "ENCOUNTER": "string"
        }
    )

    relationships = {
        "Patients_to_Encounters":
            check_relationship(
                patients, encounters, "Id", "PATIENT"
            ),

        "Patients_to_Conditions":
            check_relationship(
                patients, conditions, "Id", "PATIENT"
            ),

        "Encounters_to_Conditions":
            check_relationship(
                encounters, conditions, "Id", "ENCOUNTER"
            ),

        "Patients_to_Procedures":
            check_relationship(
                patients, procedures, "Id", "PATIENT"
            ),

        "Encounters_to_Procedures":
            check_relationship(
                encounters, procedures, "Id", "ENCOUNTER"
            ),
    }

    relationship_rows = []

    for name, result in relationships.items():
        row = {"Relationship": name}
        row.update(result.to_dict())
        relationship_rows.append(row)

    report = pd.DataFrame(relationship_rows)

    report.to_csv(
        REPORT_DIR / "relationship_validation.csv",
        index=False
    )

    print("\nRelationship validation:")
    print(report.to_string(index=False))

    if not report["Passed"].all():
        raise RuntimeError(
            "One or more dataset relationships failed validation."
        )

    return report


# ---------------------------------------------------------
# MAIN ENTRY POINT
# ---------------------------------------------------------

if __name__ == "__main__":

    pipeline_summary = run_all_pipelines()

    relationship_report = validate_dataset_relationships()

    print("\nAll dataset pipelines completed successfully.")
    print(f"Pipeline summary saved: {REPORT_DIR}")
