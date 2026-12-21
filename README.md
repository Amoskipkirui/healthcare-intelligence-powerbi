# Healthcare Intelligence | End-to-End Data Analytics

**Transforming synthetic healthcare data into meaningful business intelligence using Python, Pandas, Power BI, DAX and SQL.**

## 1. Project Overview

Healthcare Intelligence is an end-to-end Data Analytics project focused on transforming raw healthcare datasets into structured, validated and interactive analytical reports.

The project demonstrates a complete analytics workflow, from data understanding and profiling to data preparation, quality validation, relational modelling, KPI development and interactive Power BI dashboard creation.

The objective is to demonstrate how a Data Analyst can transform multiple related datasets into meaningful insights for understanding patient demographics, healthcare encounters, condition records and procedure activity.

## 2. Dashboard Overview

The Power BI solution contains five interactive analytical pages:

| Dashboard Page | Analytical Focus |
|---|---|
| Executive Overview | High-level patient, encounter, condition and procedure KPIs |
| Patient Intelligence | Patient demographics, age groups, gender, race, ethnicity and geographical distribution |
| Encounter Analytics | Encounter volumes, trends, classes, descriptions and recorded durations |
| Condition Analytics | Condition records, trends, descriptions, encounter classes and recorded durations |
| Procedure Analytics | Procedure volumes, descriptions, encounter classes, base costs and reason availability |

### Download the Power BI Dashboard

**[Download Healthcare Intelligence Power BI Dashboard (.pbix)](dashboard/Healthcare_Intelligence.pbix)**

Download the Power BI file and open it using Microsoft Power BI Desktop to explore the report and its interactive features.

### Dashboard Screenshots

#### 1. Executive Overview

![Healthcare Intelligence - Executive Overview](dashboard/screenshots/executive_overview.png)

#### 2. Patient Intelligence

![Healthcare Intelligence - Patient Intelligence](dashboard/screenshots/patient_intelligence.png)

#### 3. Encounter Analytics

![Healthcare Intelligence - Encounter Analytics](dashboard/screenshots/encounter_analytics.png)

#### 4. Condition Analytics

![Healthcare Intelligence - Condition Analytics](dashboard/screenshots/condition_analytics.png)

#### 5. Procedure Analytics

![Healthcare Intelligence - Procedure Analytics](dashboard/screenshots/procedure_analytics.png)

**Note:** This project uses synthetic healthcare data. The dashboard findings are illustrative and should not be interpreted as actual hospital statistics.

## 3. Dataset Overview

The project uses four interconnected CSV datasets generated from synthetic healthcare records.

| Dataset | Records | Description |
|---|---:|---|
| Patients | 1,171 | Patient demographics and attributes |
| Encounters | 53,346 | Healthcare encounter records |
| Conditions | 8,376 | Recorded patient condition entries |
| Procedures | 34,981 | Recorded procedure entries |
| **Total** | **97,874** | **Four related datasets** |

The datasets are connected through patient and encounter identifiers to support integrated analysis.

## 4. Technology Stack

| Technology | Application |
|---|---|
| Python | Data profiling, cleaning, validation and pipeline automation |
| Pandas | Data manipulation and preparation |
| NumPy | Numerical operations and data handling |
| Power BI Desktop | Data modelling and interactive dashboards |
| Power Query | Data transformation and data type management |
| DAX | KPI development and analytical calculations |
| SQL Server (T-SQL) | Supplementary analytical query examples |
| Git and GitHub | Version control and project documentation |

## 5. Project Methodology

The project follows a structured end-to-end Data Analytics workflow.

### 5.1 Data Understanding

- Inspected dataset structures, dimensions and column definitions.
- Identified dataset grain, identifiers and relationships.
- Examined the meaning and role of important attributes.

### 5.2 Data Profiling

- Analysed missing and distinct values.
- Examined data types, duplicates and distributions.
- Reviewed numerical summaries and date ranges.
- Identified potential data quality issues.

### 5.3 Data Quality Validation

- Tested identifier uniqueness.
- Checked duplicate records.
- Validated primary and foreign key relationships.
- Checked date validity and chronological order.
- Investigated numerical consistency and missing-value patterns.

### 5.4 Data Cleaning and Preparation

- Converted date fields into appropriate datetime formats.
- Standardised identifiers and code fields as text.
- Restored leading zeros in ZIP codes.
- Preserved legitimate missing values.
- Applied dataset-specific cleaning rules.
- Revalidated prepared datasets.

### 5.5 Data Modelling

- Established relationships between Patients, Encounters, Conditions and Procedures.
- Created dedicated date dimensions.
- Developed a relational Power BI semantic model.
- Configured filtering and reporting relationships.

### 5.6 DAX and KPI Development

Created analytical measures to examine:

- Patient volumes and demographics.
- Encounter volumes and average encounters per patient.
- Condition record volumes and distinct condition codes.
- Procedure record volumes and base costs.
- Recorded encounter and condition durations.

### 5.7 Dashboard Development

Developed five interactive Power BI pages using:

- KPI cards.
- Line charts.
- Clustered bar charts.
- Donut charts.
- Geographic mapping.
- Dropdown slicers.
- Cross-filtering.
- Page navigation.

### 5.8 Quality Assurance

- Reconciled key analytical measures.
- Tested data relationships and calculations.
- Verified slicer interactions and page navigation.
- Tested the reusable Python preparation pipeline.
- Developed automated unit tests.

## 6. Python Data Preparation Library

A reusable Python analytics library was developed as part of this project to support repeatable data preparation and validation workflows.

The library contains:

| File | Purpose |
|---|---|
| `profiling.py` | Reusable dataset profiling functions |
| `validation.py` | Data quality validation functions |
| `pipeline.py` | Reusable CSV preparation pipeline |
| `run_pipeline.py` | Orchestrates the four healthcare dataset pipelines |
| `cleaners/` | Dataset-specific cleaning modules |
| `tests/` | Automated unit tests |

### Pipeline Verification Results

The complete Python pipeline was executed against all four healthcare datasets.

| Dataset | Raw Rows | Cleaned Rows | Configured Checks Passed |
|---|---:|---:|---:|
| Patients | 1,171 | 1,171 | 5 |
| Encounters | 53,346 | 53,346 | 10 |
| Conditions | 8,376 | 8,376 | 4 |
| Procedures | 34,981 | 34,981 | 4 |
| **Total** | **97,874** | **97,874** | **23** |

All 23 configured validation checks passed during the recorded pipeline run.

Five cross-dataset relationship checks also passed, with no unmatched patient or encounter references.

All four datasets retained their original record counts after preparation.

### Automated Testing

The Python library includes automated unit tests covering:

- Dataset profiling.
- Key uniqueness and duplicate detection.
- Date validity and chronology.
- Relationship validation.
- Dataset-specific cleaning functions.
- Pipeline execution and failure handling.

**Recorded test result: 12 out of 12 tests passed.**

## 7. SQL Analysis

The `sql/` directory contains supplementary SQL Server (T-SQL) examples demonstrating:

- Dataset record counting.
- Aggregation and grouping.
- Filtering and sorting.
- Date-based analysis.
- Top 10 analysis.
- Relational joins.
- Data quality checks.
- Procedure and encounter analysis.

**Note:** SQL queries are supplementary examples. The original data preparation and dashboard workflow was completed using Python and Power BI. The SQL examples are not presented as queries executed in the original project.

## 8. Repository Structure

```text
healthcare-intelligence-powerbi/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── dashboard/
│   ├── Healthcare_Intelligence.pbix
│   └── screenshots/
│       ├── executive_overview.png
│       ├── patient_intelligence.png
│       ├── encounter_analytics.png
│       ├── condition_analytics.png
│       └── procedure_analytics.png
│
├── python/
│   ├── README.md
│   ├── __init__.py
│   ├── profiling.py
│   ├── validation.py
│   ├── pipeline.py
│   ├── run_pipeline.py
│   └── cleaners/
│       ├── __init__.py
│       ├── patients_cleaner.py
│       ├── encounters_cleaner.py
│       ├── conditions_cleaner.py
│       └── procedures_cleaner.py
│
├── sql/
│   ├── README.md
│   └── analysis_queries.sql
│
└── tests/
    └── test_analytics_library.py
```

Raw and prepared datasets, generated profiling reports and virtual environment files are excluded from version control through `.gitignore`.

## 9. Important Data Considerations

- The datasets contain synthetic healthcare records, not actual patient information.
- Dataset counts describe the supplied sample and should not be interpreted as real-world healthcare statistics.
- Missing values were preserved where their meaning could not be established.
- The 2020 reporting period is partial, with the latest records extending to 28 April 2020.
- Recorded condition start and stop dates are not necessarily equivalent to the actual clinical duration of an illness.
- Procedure base costs are presented without assuming a currency.
- Some procedure codes are associated with multiple descriptions; code-to-description relationships were not forced.

## 10. Project Outcomes

This project demonstrates practical capabilities in:

- End-to-end data preparation.
- Data profiling and quality validation.
- Relational data modelling.
- Python pipeline development.
- SQL analytical querying.
- DAX and KPI development.
- Interactive Power BI dashboard design.
- Automated testing.
- Technical documentation and version control.

The project also demonstrates the importance of building repeatable analytical workflows, validating data relationships and communicating findings through business intelligence dashboards.

## 11. Future Improvements

Potential extensions include:

- Connecting the analytical workflow to a relational database.
- Scheduling automated data preparation and report refreshes.
- Expanding statistical analysis.
- Adding more advanced time-intelligence measures.
- Integrating additional operational datasets.
- Developing an executive insights and recommendations page.

## 12. Author

**Amos Kipkirui**

Data Analytics | Business Intelligence | Python | SQL | Power BI

**GitHub:** [Amoskipkirui](https://github.com/Amoskipkirui)

**Project Repository:** [Healthcare Intelligence – End-to-End Data Analytics](https://github.com/Amoskipkirui/healthcare-intelligence-powerbi)

---

*This project demonstrates a reusable approach to understanding, preparing, validating, analysing and communicating data through business intelligence solutions.*
