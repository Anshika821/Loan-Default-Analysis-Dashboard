# Loan Default Analysis and Dashboard

A practical, end-to-end banking & finance data analytics portfolio project built using **Python (Pandas, NumPy, Matplotlib, Seaborn)**, **Oracle SQL**, and **Microsoft Power BI**.

---

## 1. Project Overview
Lending institutions must balance loan growth against credit default risk. This project analyzes **32,581** historical loan applications to identify key drivers of loan defaults across **loan grades**, **loan purposes**, **borrower income groups**, and **home ownership**, and presents the findings through an interactive dashboard and SQL/Python validation pipeline.

### Key Portfolio Metrics (Cleaned Dataset: 32,411 Loans)
| KPI | Value |
|---|---:|
| **Total Loan Applications** | 32,411 |
| **Total Loan Amount** | $310,937,900 |
| **Defaulted Loans** | 7,089 |
| **Non-Defaulted Loans** | 25,322 |
| **Overall Default Rate** | 21.87% |
| **Average Loan Amount** | $9,593.59 |
| **Average Interest Rate** | 11.02% |

---

## 2. Folder Structure (GitHub-Ready)

```text
loan-default-analysis/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/
│   │   └── credit_risk_dataset.csv
│   └── processed/
│       └── cleaned_loan_data.csv
├── notebooks/
│   └── 01_loan_default_cleaning_and_eda.ipynb
├── src/
│   ├── run_cleaning_and_eda.py
│   ├── generate_dashboard_preview.py
│   └── validate_reconciliation.py
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_load_data.ctl
│   ├── 02_oracle_import.py
│   ├── 03_analysis_queries.sql
│   └── 04_views.sql
├── powerbi/
│   ├── dax_measures.dax
│   ├── powerbi_theme.json
│   ├── POWERBI_DASHBOARD_GUIDE.md
│   └── dashboard_preview.html
├── outputs/
│   ├── charts/
│   │   ├── 01_loan_status_distribution.png
│   │   ├── 02_loan_amount_distribution.png
│   │   ├── 03_defaults_by_grade.png
│   │   ├── 04_defaults_by_purpose.png
│   │   └── 05_income_wise_loan_analysis.png
│   ├── python_metrics.json
│   └── validation_results.json
└── docs/
    ├── project_overview.md
    ├── data_dictionary.md
    ├── data_quality_report.md
    ├── validation_report.md
    └── business_insights.md
```

---

## 3. Dataset Summary
- **Source:** Public Credit Risk Dataset (`data/raw/credit_risk_dataset.csv`) — `32,581` raw rows, `12` columns.
- **Target Variable:** `loan_status` (`0` = Non-Default, `1` = Default).
- **Cleaned Output:** `data/processed/cleaned_loan_data.csv` — `32,411` rows, `16` columns (after removing `165` duplicates and `5` age outliers `> 100`, imputing `person_emp_length` and `loan_int_rate`, cleaning categories, and deriving `loan_id`, `loan_status_label`, `income_group`, and `loan_amount_band`).

Full details: [docs/data_dictionary.md](docs/data_dictionary.md) and [docs/data_quality_report.md](docs/data_quality_report.md).

---

## 4. How to Run Each Layer

### Phase 2: Python Cleaning & EDA
```bash
pip install -r requirements.txt
python src/run_cleaning_and_eda.py
```
Or open and run [notebooks/01_loan_default_cleaning_and_eda.ipynb](notebooks/01_loan_default_cleaning_and_eda.ipynb).  
Outputs: `data/processed/cleaned_loan_data.csv`, `outputs/python_metrics.json`, and 5 charts in `outputs/charts/`.

### Phase 3: Oracle SQL Database & Queries
1. Create the tables (`loan_grade_ref` and `loan_applications`) and seed grade metadata:
   ```sql
   @sql/01_create_tables.sql
   ```
2. Import `data/processed/cleaned_loan_data.csv` using **SQL*Loader** (`sql/02_load_data.ctl`) or **Python (`oracledb`)**:
   ```bash
   python sql/02_oracle_import.py
   ```
3. Create views and run analysis queries:
   ```sql
   @sql/04_views.sql
   @sql/03_analysis_queries.sql
   ```

### Phase 4: Microsoft Power BI Dashboard
- Open `powerbi/dashboard_preview.html` in any browser for an immediate interactive preview (5 KPI cards, 5 charts, 4 slicers, and 2 drill-downs backed by the cleaned dataset).
- To save the native `.pbix` file in **Power BI Desktop**, follow [powerbi/POWERBI_DASHBOARD_GUIDE.md](powerbi/POWERBI_DASHBOARD_GUIDE.md) using `data/processed/cleaned_loan_data.csv`, `powerbi/dax_measures.dax`, and `powerbi/powerbi_theme.json`.

### Phase 5: Validation & Reconciliation
```bash
python src/validate_reconciliation.py
```
Verifies 100% agreement across Python and SQL counts, totals, default rates, grade breakdowns, and purpose breakdowns (results saved in `outputs/validation_results.json` and documented in [docs/validation_report.md](docs/validation_report.md)).

---

## 5. Top Business Insights
1. **Loan Grade Risk Cliff at Grade D:** Default rates rise from **9.96%** (Grade A) and **20.76%** (Grade C) to **59.06%** (Grade D) and **98.44%** (Grade G).
2. **Highest-Risk Purposes:** **Debt Consolidation (28.68%)**, **Medical (26.76%)**, and **Home Improvement (26.15%)** default well above **Venture (14.86%)** and **Education (17.26%)**.
3. **Income Inverse Trend:** **Low (`<35K`)** income borrowers default at **45.10%** despite smaller loans (`$5,915` avg), compared to **9.04%** for **High (`85K+`)** income borrowers (`$13,372` avg).
4. **Home Ownership Effect:** **Renters** default at **31.62%**, over 4x higher than **Homeowners (`7.49%`)**.

Full insights: [docs/business_insights.md](docs/business_insights.md).
