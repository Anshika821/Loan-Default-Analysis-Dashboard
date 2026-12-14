-- ============================================================================
-- Loan Default Analysis - Phase 3: Oracle SQL Business Analysis Queries
-- File: 03_analysis_queries.sql
-- Purpose: Analyze overall portfolio KPIs, loan grades, loan purposes,
--          income groups, and high-risk segments using beginner-friendly SQL.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Overall Portfolio KPIs
--    (Total Applications, Total Loan Amount, Defaulted Loans, Default Rate)
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                                                       AS total_loan_applications,
    SUM(loan_amnt)                                                 AS total_loan_amount,
    ROUND(AVG(loan_amnt), 2)                                       AS avg_loan_amount,
    SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END)               AS defaulted_loans,
    SUM(CASE WHEN loan_status = 0 THEN 1 ELSE 0 END)               AS non_defaulted_loans,
    ROUND(
        SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    )                                                              AS default_rate_pct
FROM loan_applications;

-- ----------------------------------------------------------------------------
-- 2. Loan Status Distribution (SELECT, GROUP BY, ORDER BY)
-- ----------------------------------------------------------------------------
SELECT
    loan_status_label,
    COUNT(*)                                                       AS total_applications,
    SUM(loan_amnt)                                                 AS total_loan_amount,
    ROUND(AVG(loan_amnt), 2)                                       AS avg_loan_amount,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)             AS share_of_applications_pct
FROM loan_applications
GROUP BY loan_status_label
ORDER BY total_applications DESC;

-- ----------------------------------------------------------------------------
-- 3. Loan Grade Analysis with JOIN & CASE
--    Joins loan_applications with loan_grade_ref to attach risk tier labels.
-- ----------------------------------------------------------------------------
SELECT
    l.loan_grade,
    g.risk_tier,
    COUNT(*)                                                       AS total_applications,
    SUM(l.loan_amnt)                                               AS total_loan_amount,
    ROUND(AVG(l.loan_amnt), 2)                                     AS avg_loan_amount,
    ROUND(AVG(l.loan_int_rate), 2)                                 AS avg_interest_rate,
    SUM(CASE WHEN l.loan_status = 1 THEN 1 ELSE 0 END)             AS defaulted_loans,
    ROUND(
        SUM(CASE WHEN l.loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    )                                                              AS default_rate_pct
FROM loan_applications l
JOIN loan_grade_ref g
    ON l.loan_grade = g.loan_grade
GROUP BY l.loan_grade, g.risk_tier
ORDER BY l.loan_grade;

-- ----------------------------------------------------------------------------
-- 4. Loan Purpose Analysis (GROUP BY, ORDER BY)
-- ----------------------------------------------------------------------------
SELECT
    loan_intent                                                    AS loan_purpose,
    COUNT(*)                                                       AS total_applications,
    SUM(loan_amnt)                                                 AS total_loan_amount,
    ROUND(AVG(loan_amnt), 2)                                       AS avg_loan_amount,
    SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END)               AS defaulted_loans,
    ROUND(
        SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    )                                                              AS default_rate_pct
FROM loan_applications
GROUP BY loan_intent
ORDER BY default_rate_pct DESC;

-- ----------------------------------------------------------------------------
-- 5. High-Risk Purposes Filter (GROUP BY + HAVING)
--    Shows only loan purposes where total defaults exceed 1,000 applications.
-- ----------------------------------------------------------------------------
SELECT
    loan_intent                                                    AS loan_purpose,
    COUNT(*)                                                       AS total_applications,
    SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END)               AS defaulted_loans,
    ROUND(
        SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    )                                                              AS default_rate_pct
FROM loan_applications
GROUP BY loan_intent
HAVING SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) > 1000
ORDER BY defaulted_loans DESC;

-- ----------------------------------------------------------------------------
-- 6. Income Group Analysis (WHERE, CASE, GROUP BY)
--    Evaluates default behavior across borrower income tiers.
-- ----------------------------------------------------------------------------
SELECT
    income_group,
    COUNT(*)                                                       AS total_applications,
    SUM(loan_amnt)                                                 AS total_loan_amount,
    ROUND(AVG(loan_amnt), 2)                                       AS avg_loan_amount,
    SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END)               AS defaulted_loans,
    ROUND(
        SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    )                                                              AS default_rate_pct,
    CASE
        WHEN SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) >= 25 THEN 'High Risk Segment'
        WHEN SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) >= 15 THEN 'Moderate Risk Segment'
        ELSE 'Low Risk Segment'
    END                                                            AS segment_risk_flag
FROM loan_applications
WHERE person_income > 0
GROUP BY income_group
ORDER BY default_rate_pct DESC;

-- ----------------------------------------------------------------------------
-- 7. Querying the Created Views (Phase 3 verification)
-- ----------------------------------------------------------------------------
SELECT * FROM vw_loan_grade_summary ORDER BY loan_grade;

SELECT * FROM vw_loan_purpose_risk_summary
WHERE defaulted_loans >= 100
ORDER BY default_rate_pct DESC;
