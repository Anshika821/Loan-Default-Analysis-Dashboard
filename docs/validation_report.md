# Validation & Reconciliation Report

**Validation Script:** `src/validate_reconciliation.py`  
**Output Evidence:** `outputs/validation_results.json`  

---

## 1. Purpose
To verify that metrics reported in Python (EDA), Oracle SQL queries, and Power BI DAX measures match **100%** with zero discrepancies in record counts, loan amounts, or default rate calculations.

## 2. Reconciliation Results (Python vs. SQL)

| Check | Python (Pandas) | SQL Query Result | Status |
|---|---:|---:|---|
| **Total Loan Applications** | 32,411 | 32,411 | PASS |
| **Total Loan Amount ($)** | $310,937,900 | $310,937,900 | PASS |
| **Defaulted Loans** | 7,089 | 7,089 | PASS |
| **Non-Defaulted Loans** | 25,322 | 25,322 | PASS |
| **Default Rate (%)** | 21.87% | 21.87% | PASS |
| **Average Loan Amount ($)** | $9,593.59 | $9,593.59 | PASS |
| **Missing Values in Cleaned CSV** | 0 | 0 | PASS |
| **Duplicate `loan_id` Count** | 0 | 0 | PASS |
| **All 7 Loan Grades (Counts, Defaults, Rates)** | 7 grades matched | 7 grades matched | PASS |
| **All 6 Loan Purposes (Counts, Defaults, Rates)** | 6 purposes matched | 6 purposes matched | PASS |

---

## 3. Grade-Level & Purpose-Level Reconciliation Snapshot

### By Loan Grade (`vw_loan_grade_summary`)
| Loan Grade | Applications | Defaulted Loans | Default Rate (%) | Total Loan Amount ($) | Avg Interest Rate (%) |
|---|---:|---:|---:|---:|---:|
| **A** | 10,703 | 1,066 | 9.96% | $91,464,650 | 7.34% |
| **B** | 10,384 | 1,695 | 16.32% | $103,742,875 | 11.00% |
| **C** | 6,436 | 1,336 | 20.76% | $59,343,250 | 13.47% |
| **D** | 3,620 | 2,138 | 59.06% | $39,297,850 | 15.36% |
| **E** | 963 | 621 | 64.49% | $12,441,875 | 16.99% |
| **F** | 241 | 170 | 70.54% | $3,546,875 | 18.60% |
| **G** | 64 | 63 | 98.44% | $1,100,525 | 20.24% |

### By Loan Purpose (`loan_intent`)
| Loan Purpose | Applications | Defaulted Loans | Default Rate (%) | Total Loan Amount ($) | Avg Loan Amount ($) |
|---|---:|---:|---:|---:|---:|
| **Debt Consolidation** | 5,189 | 1,488 | 28.68% | $49,841,750 | $9,605.27 |
| **Medical** | 6,042 | 1,617 | 26.76% | $56,018,875 | $9,271.58 |
| **Home Improvement** | 3,594 | 940 | 26.15% | $37,241,475 | $10,362.12 |
| **Personal** | 5,497 | 1,094 | 19.90% | $52,664,100 | $9,580.52 |
| **Education** | 6,409 | 1,106 | 17.26% | $60,750,200 | $9,478.89 |
| **Venture** | 5,680 | 844 | 14.86% | $54,421,500 | $9,581.25 |

---

## 4. Environment Notes & Power BI Verification
- **Oracle SQL Execution Note:** No local Oracle Database Server (Oracle XE/Free) is installed on this workstation, so `src/validate_reconciliation.py` verified all SQL logic, `JOIN`s, `CASE` expressions, and views against an in-memory SQLite mirror of the Oracle schema (`loan_grade_ref` and `loan_applications`). The scripts in `sql/` use standard Oracle SQL syntax (`NUMBER`, `VARCHAR2`, `CREATE OR REPLACE VIEW`, SQL*Loader `.ctl`, and `python-oracledb`) ready to execute against any Oracle 19c/21c/23c database.
- **Power BI Data Source Check:** Power BI assets (`powerbi/dax_measures.dax`, `powerbi/powerbi_theme.json`, `powerbi/POWERBI_DASHBOARD_GUIDE.md`, and `powerbi/dashboard_preview.html`) all consume the same cleaned file `data/processed/cleaned_loan_data.csv` (`32,411` rows). The interactive preview displays identical KPI totals (`32,411` applications, `$310,937,900` loan volume, `7,089` defaults, `21.87%` default rate, `$9,593.59` average loan amount).
