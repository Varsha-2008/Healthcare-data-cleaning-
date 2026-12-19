# 🏥 Healthcare Data Cleaning & Preparation

A reproducible Python pipeline that turns messy patient records into a clean, anonymized, analysis-ready dataset, with automated quality checks and tests.

> ⚠️ Uses **100% synthetic data**. Never commit real patient data (PHI) to GitHub.

## Features
- Column name standardization and text cleanup
- Duplicate removal
- Gender label standardization (`M`, `female`, `FEMALE` → `Male` / `Female`)
- Mixed date format parsing and date-logic fixes (discharge before admission)
- Blood pressure split into systolic / diastolic
- Temperature unit fix (°F → °C)
- Outlier handling using clinical valid ranges
- Missing value imputation with `*_was_missing` flags
- Feature engineering: BMI, length of stay, age group
- Anonymization (name dropped, ID hashed)
- Before/after data quality report (JSON) and validation checks
- Unit tests with pytest

## Project Structure
```
healthcare-data-cleaning/
├── data/
│   ├── raw/                  # messy input
│   └── processed/            # cleaned output
├── docs/
│   ├── data_dictionary.md
│   └── cleaning_decisions.md
├── reports/                  # data_quality_report.json
├── src/
│   ├── config.py             # ranges, mappings, paths
│   ├── cleaning.py           # cleaning functions
│   ├── validation.py         # profiling + checks
│   ├── generate_sample_data.py
│   └── pipeline.py           # end-to-end runner
├── tests/
├── requirements.txt
├── Makefile
└── README.md
```

## Quick Start
```bash
git clone https://github.com/<your-username>/healthcare-data-cleaning.git
cd healthcare-data-cleaning
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.generate_sample_data   # creates data/raw/sample_patients_raw.csv
python -m src.pipeline               # creates data/processed/patients_clean.csv
pytest -q                            # run tests
```

Use your own file:
```bash
python -m src.pipeline --input path/to/file.csv --output data/processed/out.csv
```

## Pipeline Steps
| # | Step | What it does |
|---|---|---|
| 1 | Clean text | Trim spaces, placeholders (`N/A`, `?`) → NaN |
| 2 | Remove duplicates | Exact rows and same patient + admission date |
| 3 | Standardize gender | Map variants to standard labels |
| 4 | Parse dates | Handles multiple formats |
| 5 | Coerce numeric | Text → numbers |
| 6 | Split BP | `120/80` → two columns |
| 7 | Fix temperature | °F → °C |
| 8 | Apply ranges | Impossible values → NaN |
| 9 | Fix date logic | Invalid discharge → blank |
| 10 | Impute | Median / "Unknown" |
| 11 | Add features | BMI, LOS, age group |
| 12 | Anonymize | Drop name, hash ID |

## Example Output (quality report)
```json
{
  "before": {"rows": 515, "duplicate_rows": 15},
  "after":  {"rows": 500, "duplicate_rows": 0},
  "checks": {"no_duplicate_rows": true, "gender_standardized": true}
}
```

## Privacy Notes
- Change `SALT` in `src/config.py` before real use.
- Real datasets are git-ignored via `.gitignore`.
- Follow HIPAA / local data-protection rules for real patient data.

## Tech Stack
Python · pandas · NumPy · pytest

## Future Improvements
- Jupyter notebook for EDA
- Streamlit data-quality dashboard
- Great Expectations validation
- Dockerfile and CI (GitHub Actions)

## License
MIT. See [LICENSE](LICENSE).
