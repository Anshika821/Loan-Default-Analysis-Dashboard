# Dataset Description & Data Dictionary

## 1. Dataset Source
- **Dataset:** Public Credit Risk Dataset (`credit_risk_dataset.csv`)
- **Origin:** Public banking/credit-risk benchmark dataset (widely used on Kaggle and university data analytics courses; mirrored from `PhilChodrow/ml-notes` GitHub repository).
- **Raw Dimensions:** `32,581` rows x `12` columns
- **Cleaned Dimensions:** `32,411` rows x `16` columns (after removing `165` duplicates and `5` age outliers, and adding `4` derived reporting columns)
- **Target / Status Field:** `loan_status` (`0` = Non-Default / Repaid, `1` = Default)

## 2. Column-by-Column Data Dictionary (`cleaned_loan_data.csv`)

| # | Column Name | Data Type | Source | Description |
|---|---|---|---|---|
| 1 | `loan_id` | Integer | Derived (PK) | Unique sequential identifier (`1` to `32,411`) added for SQL primary key & Power BI row counting |
| 2 | `person_age` | Integer | Raw | Borrower age in years (`20` to `94` after removing 5 erroneous ages `>100`) |
| 3 | `person_income` | Integer | Raw | Annual borrower income in USD (`$4,000` to `$2,039,784` in cleaned data) |
| 4 | `person_home_ownership` | String | Raw (Cleaned) | Housing status standardized to Title Case: `Rent`, `Mortgage`, `Own`, `Other` |
| 5 | `person_emp_length` | Float (1 dec) | Raw (Imputed) | Employment length in years (impossible values `>60` treated as missing; missing values imputed with median `4.0` years) |
| 6 | `loan_intent` | String | Raw (Cleaned) | Purpose of the loan: `Education`, `Medical`, `Venture`, `Personal`, `Debt Consolidation`, `Home Improvement` |
| 7 | `loan_grade` | String (1 char) | Raw | Credit risk grade assigned by lender (`A` = lowest risk to `G` = highest risk) |
| 8 | `loan_amnt` | Integer | Raw | Requested/issued loan amount in USD (`$500` to `$35,000`) |
| 9 | `loan_int_rate` | Float (2 dec) | Raw (Imputed) | Annual interest rate in % (`5.42%` to `23.22%`; missing values imputed using the median rate of each `loan_grade`) |
| 10 | `loan_status` | Integer (0/1) | Raw | Binary default indicator (`0` = Non-Default, `1` = Default) |
| 11 | `loan_percent_income` | Float (4 dec) | Raw | Ratio of loan amount to borrower annual income (`0.00` to `0.83`) |
| 12 | `cb_person_default_on_file` | String | Raw (Cleaned) | Whether borrower has a prior historical default on credit bureau file (`Yes` or `No`) |
| 13 | `cb_person_cred_hist_length` | Integer | Raw | Length of borrower credit history in years (`2` to `30`) |
| 14 | `loan_status_label` | String | Derived | Human-readable status label: `Non-Default` (`0`) or `Default` (`1`) |
| 15 | `income_group` | String | Derived | Borrower income bracket: `Low (<35K)`, `Lower-Middle (35K-55K)`, `Upper-Middle (55K-85K)`, `High (85K+)` |
| 16 | `loan_amount_band` | String | Derived | Loan size bracket: `Small (<5K)`, `Medium (5K-10K)`, `Large (10K-20K)`, `Very Large (20K+)` |
