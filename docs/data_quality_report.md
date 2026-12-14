# Basic Data Quality Report

**Source File:** `data/raw/credit_risk_dataset.csv`  
**Cleaned Output File:** `data/processed/cleaned_loan_data.csv`  

---

## 1. Summary of Data Quality Audit

| Quality Check | Raw Dataset | Cleaned Dataset | Action Taken |
|---|---:|---:|---|
| **Total Rows** | 32,581 | 32,411 | Removed 165 duplicates + 5 implausible age records |
| **Total Columns** | 12 | 16 | Added `loan_id`, `loan_status_label`, `income_group`, `loan_amount_band` |
| **Exact Duplicate Rows** | 165 | 0 | Removed via `drop_duplicates()` |
| **Missing `person_emp_length`** | 895 | 0 | Imputed with overall median (`4.0` years) |
| **Missing `loan_int_rate`** | 3,116 | 0 | Imputed with median interest rate of each `loan_grade` |
| **Age Outliers (`> 100`)** | 5 | 0 | Removed records with ages `123` and `144` (max age now `94`) |
| **Employment Length Outliers (`> 60`)** | 2 | 0 | Converted `123.0` years (at age 21–22) to `NaN`, then median-imputed (`4.0`) |

---

## 2. Detailed Issues & Remediation Logic

### A. Duplicate Records (`165` rows)
- **Finding:** `165` rows in the raw CSV were 100% identical across all 12 columns.
- **Remediation:** Dropped exact duplicates so loan application counts and dollar sums are not inflated.

### B. Implausible Outliers
- **Borrower Age (`person_age > 100`):** `5` records contained ages `123` (2 rows) and `144` (3 rows, one of which also reported `$6,000,000` income). These `5` corrupted records were removed, leaving valid ages between `20` and `94`.
- **Employment Length (`person_emp_length > 60`):** `2` records reported `123.0` years of employment for borrowers aged `21` and `22`. Rather than discarding the entire loan application, those impossible values were replaced with `NaN` and imputed with the median (`4.0` years).

### C. Missing Values
- **`person_emp_length` (`895` missing + `2` invalid = `897` imputed):** Filled with the dataset median of `4.0` years because employment length is right-skewed (`mean = 4.76`, `max = 41.0`).
- **`loan_int_rate` (`3,116` missing):** Imputed using the median interest rate per `loan_grade`, because interest rates scale strictly with credit grade:
  - Grade A: `7.49%`
  - Grade B: `10.99%`
  - Grade C: `13.48%`
  - Grade D: `15.31%`
  - Grade E: `16.82%`
  - Grade F: `18.54%`
  - Grade G: `20.16%`

### D. Categorical Standardization
- **`loan_intent`:** Converted concatenated uppercase codes (`DEBTCONSOLIDATION`, `HOMEIMPROVEMENT`) to readable labels (`Debt Consolidation`, `Home Improvement`, `Education`, `Medical`, `Venture`, `Personal`).
- **`person_home_ownership`:** Standardized to Title Case (`Rent`, `Mortgage`, `Own`, `Other`).
- **`cb_person_default_on_file`:** Converted `Y` / `N` to `Yes` / `No`.
- **Derived Fields:** Added `loan_id` (unique PK), `loan_status_label` (`Non-Default` / `Default`), `income_group`, and `loan_amount_band` for consistent SQL and Power BI slicing.

---

## 3. Post-Cleaning Verification
- **Missing values across all 16 columns:** `0`
- **Duplicate rows or duplicate `loan_id`s:** `0`
- **Ready for Oracle SQL and Power BI ingestion:** Yes.
