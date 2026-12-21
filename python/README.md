
# Python Analytics Library

A reusable Python library for data profiling, data quality validation, dataset cleaning and preparation pipeline automation.

Developed through the Healthcare Intelligence project and designed for reuse across different industries.

## 1. Capabilities

- Data inspection and profiling
- Missing-value and duplicate analysis
- Primary-key and foreign-key validation
- Date validity and chronology checks
- Dataset-specific cleaning
- Reusable preparation pipelines
- Data quality reports
- Cross-dataset relationship validation

## 2. Project Structure

```text
python/
├── __init__.py
├── profiling.py
├── validation.py
├── pipeline.py
├── run_pipeline.py
└── cleaners/
    ├── __init__.py
    ├── patients_cleaner.py
    ├── encounters_cleaner.py
    ├── conditions_cleaner.py
    └── procedures_cleaner.py
```

## 3. Installation

From the repository root:

```bash
python -m venv .venv
```

Activate on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 4. Input Data Structure

The healthcare pipeline expects:

```text
data/
└── raw/
    ├── patients.csv
    ├── encounters.csv
    ├── conditions.csv
    └── procedures.csv
```

## 5. Using the Profiling Module

```python
import pandas as pd

from python.profiling import (
    create_profile,
    dataset_overview
)

df = pd.read_csv("data/raw/patients.csv")

profile = create_profile(df)
overview = dataset_overview(df)

print(profile)
print(overview)
```

## 6. Using the Validation Module

```python
from python.validation import (
    check_key_quality,
    check_duplicates,
    check_date_validity
)

print(check_key_quality(df, "Id"))
print(check_duplicates(df))
print(check_date_validity(df, "BIRTHDATE"))
```

## 7. Using a Dataset Cleaner

```python
from python.cleaners.patients_cleaner import clean_patients

cleaned_patients = clean_patients(df)
```

Available functions:

- clean_patients()
- clean_encounters()
- clean_conditions()
- clean_procedures()

## 8. Running the Complete Pipeline

From the repository root:

```bash
python -m python.run_pipeline
```

The runner profiles the raw datasets, applies cleaners, performs configured validations, saves cleaned files and checks dataset relationships.

## 9. Output Structure

```text
data/
└── cleaned/
    ├── patients_clean.csv
    ├── encounters_clean.csv
    ├── conditions_clean.csv
    └── procedures_clean.csv

reports/
└── data_profiling/
    ├── raw profiles
    ├── cleaned profiles
    ├── validation reports
    ├── pipeline_summary.csv
    └── relationship_validation.csv
```

## 10. Data Quality Principles

- Preserve original raw data.
- Never delete records automatically.
- Do not impute missing values without justification.
- Treat identifiers and codes as identifiers.
- Validate relationships before combining datasets.
- Investigate failed checks before reporting results.
- Document assumptions and transformations.

## 11. Extending the Library

To use the library in a new industry:

1. Create a dataset-specific cleaner.
2. Define the required input columns.
3. Apply justified transformations.
4. Configure validation checks.
5. Register the dataset in the pipeline.
6. Test the results before deployment.

## Technologies

Python | Pandas | NumPy

Author: Amos Kipkirui
