
import unittest
import tempfile
from pathlib import Path

import pandas as pd

from python.profiling import create_profile, dataset_overview
from python.validation import (
    check_key_quality,
    check_duplicates,
    check_date_validity,
    check_date_order,
    check_relationship,
)
from python.pipeline import run_csv_pipeline

from python.cleaners.patients_cleaner import clean_patients
from python.cleaners.encounters_cleaner import clean_encounters
from python.cleaners.conditions_cleaner import clean_conditions
from python.cleaners.procedures_cleaner import clean_procedures


class TestAnalyticsLibrary(unittest.TestCase):

    def test_profiling(self):
        df = pd.DataFrame({
            "CustomerID": [1, 2, 3],
            "Age": [25, None, 40]
        })

        profile = create_profile(df)
        self.assertEqual(profile.loc["Age", "Missing_Values"], 1)

        overview = dataset_overview(df)
        self.assertEqual(overview["Rows"], 3)

    def test_unique_key(self):
        df = pd.DataFrame({"Id": ["A", "B", "C"]})
        result = check_key_quality(df, "Id")

        self.assertTrue(result["Is_Unique_Key"])

    def test_duplicate_detection(self):
        df = pd.DataFrame({"Id": [1, 1, 2]})
        result = check_duplicates(df, "Id")

        self.assertEqual(result["Duplicate_Occurrences"], 1)
        self.assertFalse(result["Passed"])

    def test_invalid_dates(self):
        df = pd.DataFrame({
            "Date": ["2025-01-01", "invalid"]
        })

        result = check_date_validity(df, "Date")

        self.assertEqual(result["Invalid_Dates"], 1)
        self.assertFalse(result["Passed"])

    def test_date_order(self):
        df = pd.DataFrame({
            "START": ["2025-02-01"],
            "STOP": ["2025-01-01"]
        })

        result = check_date_order(df, "START", "STOP")

        self.assertEqual(result["Invalid_Date_Order"], 1)

    def test_relationship(self):
        parent = pd.DataFrame({"Id": ["P1", "P2"]})
        child = pd.DataFrame({"PATIENT": ["P1", "P2", "P1"]})

        result = check_relationship(
            parent, child, "Id", "PATIENT"
        )

        self.assertTrue(result["Passed"])

    def test_patient_cleaner(self):
        df = pd.DataFrame({
            "Id": ["P1"],
            "BIRTHDATE": ["2000-01-01"],
            "DEATHDATE": [None],
            "ZIP": [1013.0]
        })

        cleaned = clean_patients(df)

        self.assertEqual(cleaned.loc[0, "ZIP"], "01013")
        self.assertTrue(pd.isna(cleaned.loc[0, "DEATHDATE"]))

    def test_encounter_cleaner(self):
        df = pd.DataFrame({
            "Id": ["E1"],
            "START": ["2020-01-01T10:00:00Z"],
            "STOP": ["2020-01-01T11:00:00Z"],
            "PATIENT": ["P1"],
            "ORGANIZATION": ["O1"],
            "PROVIDER": ["PR1"],
            "PAYER": ["PY1"],
            "ENCOUNTERCLASS": ["outpatient"],
            "CODE": [12345.0],
            "DESCRIPTION": ["Routine visit"],
            "BASE_ENCOUNTER_COST": [100.0],
            "TOTAL_CLAIM_COST": [100.0],
            "PAYER_COVERAGE": [80.0],
            "REASONCODE": [456.0],
            "REASONDESCRIPTION": ["Check up"]
        })

        cleaned = clean_encounters(df)

        self.assertEqual(cleaned.loc[0, "CODE"], "12345")
        self.assertEqual(cleaned.loc[0, "REASONCODE"], "456")

        # Check timezone-aware datetime without requiring
        # a specific datetime precision (ns, us, etc.).
        self.assertIsInstance(
            cleaned["START"].dtype,
            pd.DatetimeTZDtype
        )

        self.assertEqual(
            str(cleaned["START"].dtype.tz),
            "UTC"
        )

    def test_condition_cleaner(self):
        df = pd.DataFrame({
            "START": ["2020-01-01"],
            "STOP": [None],
            "PATIENT": ["P1"],
            "ENCOUNTER": ["E1"],
            "CODE": ["12345678"],
            "DESCRIPTION": ["Example condition"]
        })

        cleaned = clean_conditions(df)

        self.assertTrue(pd.isna(cleaned.loc[0, "STOP"]))
        self.assertEqual(cleaned.loc[0, "CODE"], "12345678")

    def test_procedure_cleaner(self):
        df = pd.DataFrame({
            "DATE": ["2020-01-01"],
            "PATIENT": ["P1"],
            "ENCOUNTER": ["E1"],
            "CODE": ["12345"],
            "DESCRIPTION": ["Example procedure"],
            "BASE_COST": [125.50],
            "REASONCODE": [None],
            "REASONDESCRIPTION": [None]
        })

        cleaned = clean_procedures(df)

        self.assertEqual(cleaned.loc[0, "BASE_COST"], 125.50)
        self.assertTrue(pd.isna(cleaned.loc[0, "REASONCODE"]))
        self.assertTrue(pd.isna(cleaned.loc[0, "REASONDESCRIPTION"]))

    def test_pipeline_success(self):
        with tempfile.TemporaryDirectory() as temp:

            root = Path(temp)
            input_file = root / "raw.csv"
            output_file = root / "cleaned" / "clean.csv"

            df = pd.DataFrame({
                "Id": ["P1", "P2"],
                "BIRTHDATE": ["2000-01-01", "1995-02-02"],
                "DEATHDATE": [None, None],
                "ZIP": [1013.0, 2143.0]
            })

            df.to_csv(input_file, index=False)

            result = run_csv_pipeline(
                input_path=input_file,
                output_path=output_file,
                cleaner=clean_patients,
                validation_checks={
                    "unique_ids": lambda data:
                        check_key_quality(data, "Id")
                },
                profile_dir=root / "reports"
            )

            self.assertTrue(output_file.exists())
            self.assertTrue(result["All_Validations_Passed"])

    def test_pipeline_stops_when_validation_fails(self):
        with tempfile.TemporaryDirectory() as temp:

            root = Path(temp)
            input_file = root / "raw.csv"
            output_file = root / "cleaned" / "clean.csv"

            df = pd.DataFrame({
                "Id": ["P1"],
                "BIRTHDATE": ["2000-01-01"],
                "DEATHDATE": [None],
                "ZIP": [1013]
            })

            df.to_csv(input_file, index=False)

            with self.assertRaises(RuntimeError):
                run_csv_pipeline(
                    input_path=input_file,
                    output_path=output_file,
                    cleaner=clean_patients,
                    validation_checks={
                        "deliberate_failure": lambda data:
                            pd.Series({"Passed": False})
                    },
                    profile_dir=root / "reports"
                )

            self.assertFalse(output_file.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
