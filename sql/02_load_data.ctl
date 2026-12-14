-- ============================================================================
-- Loan Default Analysis - Phase 3: SQL*Loader Control File
-- File: 02_load_data.ctl
-- Purpose: Bulk-load data/processed/cleaned_loan_data.csv into Oracle table
--          LOAN_APPLICATIONS using Oracle SQL*Loader.
--
-- Usage:
--   sqlldr userid=username/password@//localhost:1521/XEPDB1 control=sql/02_load_data.ctl log=outputs/sqlldr_load.log
-- ============================================================================

OPTIONS (SKIP=1, ERRORS=50)
LOAD DATA
INFILE 'data/processed/cleaned_loan_data.csv'
TRUNCATE
INTO TABLE loan_applications
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    loan_id,
    person_age,
    person_income,
    person_home_ownership,
    person_emp_length,
    loan_intent,
    loan_grade,
    loan_amnt,
    loan_int_rate,
    loan_status,
    loan_percent_income,
    cb_person_default_on_file,
    cb_person_cred_hist_length,
    loan_status_label,
    income_group,
    loan_amount_band
)
