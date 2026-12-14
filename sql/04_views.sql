-- ============================================================================
-- Loan Default Analysis - Phase 3: Oracle SQL Views
-- File: 04_views.sql
-- Purpose: Create 2 simple, reusable views for Power BI and reporting.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- View 1: vw_loan_grade_summary
-- Summarizes loan volume, defaulted count, default rate, total amount, and
-- average interest rate by loan grade (joined with risk_tier metadata).
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_loan_grade_summary AS
SELECT
    l.loan_grade,
    g.risk_tier,
    g.grade_description,
    COUNT(*)                                                       AS total_applications,
    SUM(l.loan_amnt)                                               AS total_loan_amount,
    ROUND(AVG(l.loan_amnt), 2)                                     AS avg_loan_amount,
    ROUND(AVG(l.loan_int_rate), 2)                                 AS avg_interest_rate,
    SUM(CASE WHEN l.loan_status = 1 THEN 1 ELSE 0 END)             AS defaulted_loans,
    SUM(CASE WHEN l.loan_status = 0 THEN 1 ELSE 0 END)             AS non_defaulted_loans,
    ROUND(
        SUM(CASE WHEN l.loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    )                                                              AS default_rate_pct
FROM loan_applications l
JOIN loan_grade_ref g
    ON l.loan_grade = g.loan_grade
GROUP BY
    l.loan_grade,
    g.risk_tier,
    g.grade_description;

-- ----------------------------------------------------------------------------
-- View 2: vw_loan_purpose_risk_summary
-- Summarizes loan applications, defaulted loans, default rate, and average
-- income by loan purpose (loan_intent) and income_group.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_loan_purpose_risk_summary AS
SELECT
    loan_intent,
    income_group,
    COUNT(*)                                                       AS total_applications,
    SUM(loan_amnt)                                                 AS total_loan_amount,
    ROUND(AVG(loan_amnt), 2)                                       AS avg_loan_amount,
    ROUND(AVG(person_income), 2)                                   AS avg_borrower_income,
    SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END)               AS defaulted_loans,
    ROUND(
        SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    )                                                              AS default_rate_pct
FROM loan_applications
GROUP BY
    loan_intent,
    income_group;
