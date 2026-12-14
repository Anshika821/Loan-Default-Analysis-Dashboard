-- ============================================================================
-- Loan Default Analysis - Phase 3: Oracle SQL Database Schema
-- File: 01_create_tables.sql
-- Purpose: Create simple, beginner-friendly tables for cleaned loan data
--          and a grade reference table for JOIN-based risk analysis.
-- ============================================================================

-- Drop existing tables safely if re-running (Oracle 23c+ supports IF EXISTS;
-- for Oracle 19c/21c, wrap in anonymous PL/SQL or run once on a clean schema)
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_loan_grade_summary';
EXCEPTION
    WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_loan_purpose_risk_summary';
EXCEPTION
    WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE loan_applications CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN NULL;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE loan_grade_ref CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN NULL;
END;
/

-- ----------------------------------------------------------------------------
-- 1. Reference Table: loan_grade_ref
--    Stores standard bank risk tiers for loan grades A through G.
-- ----------------------------------------------------------------------------
CREATE TABLE loan_grade_ref (
    loan_grade        CHAR(1)       PRIMARY KEY,
    risk_tier         VARCHAR2(20)  NOT NULL,
    grade_description VARCHAR2(100) NOT NULL
);

-- Populate the 7 standard loan grades
INSERT INTO loan_grade_ref (loan_grade, risk_tier, grade_description) VALUES ('A', 'Low Risk',    'Prime credit profile with lowest interest rates');
INSERT INTO loan_grade_ref (loan_grade, risk_tier, grade_description) VALUES ('B', 'Low-Medium',  'Strong credit profile with low historical defaults');
INSERT INTO loan_grade_ref (loan_grade, risk_tier, grade_description) VALUES ('C', 'Medium Risk', 'Average credit profile with moderate default exposure');
INSERT INTO loan_grade_ref (loan_grade, risk_tier, grade_description) VALUES ('D', 'Elevated',    'Subprime profile with noticeably higher default rates');
INSERT INTO loan_grade_ref (loan_grade, risk_tier, grade_description) VALUES ('E', 'High Risk',   'High interest tier with elevated default likelihood');
INSERT INTO loan_grade_ref (loan_grade, risk_tier, grade_description) VALUES ('F', 'Very High',   'Severe credit risk requiring strict underwriting');
INSERT INTO loan_grade_ref (loan_grade, risk_tier, grade_description) VALUES ('G', 'Critical',    'Highest risk grade with extreme default rates');
COMMIT;

-- ----------------------------------------------------------------------------
-- 2. Main Fact Table: loan_applications
--    Matches data/processed/cleaned_loan_data.csv column-for-column.
-- ----------------------------------------------------------------------------
CREATE TABLE loan_applications (
    loan_id                   NUMBER(10)     PRIMARY KEY,
    person_age                NUMBER(3)      NOT NULL,
    person_income             NUMBER(12)     NOT NULL,
    person_home_ownership     VARCHAR2(20)   NOT NULL,
    person_emp_length         NUMBER(5,1)    NOT NULL,
    loan_intent               VARCHAR2(30)   NOT NULL,
    loan_grade                CHAR(1)        NOT NULL,
    loan_amnt                 NUMBER(10)     NOT NULL,
    loan_int_rate             NUMBER(5,2)    NOT NULL,
    loan_status               NUMBER(1)      NOT NULL CHECK (loan_status IN (0, 1)),
    loan_percent_income       NUMBER(6,4)    NOT NULL,
    cb_person_default_on_file VARCHAR2(5)    NOT NULL,
    cb_person_cred_hist_length NUMBER(3)     NOT NULL,
    loan_status_label         VARCHAR2(15)   NOT NULL,
    income_group              VARCHAR2(30)   NOT NULL,
    loan_amount_band          VARCHAR2(25)   NOT NULL,
    CONSTRAINT fk_loan_grade
        FOREIGN KEY (loan_grade)
        REFERENCES loan_grade_ref (loan_grade)
);

-- Helpful indexes for filtering and grouping in BI/SQL queries
CREATE INDEX idx_loan_grade   ON loan_applications (loan_grade);
CREATE INDEX idx_loan_intent  ON loan_applications (loan_intent);
CREATE INDEX idx_loan_status  ON loan_applications (loan_status);
CREATE INDEX idx_income_group ON loan_applications (income_group);
