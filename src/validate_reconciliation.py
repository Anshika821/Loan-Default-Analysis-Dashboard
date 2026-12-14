"""
Loan Default Analysis - Phase 5: Validation & Reconciliation Script
-------------------------------------------------------------------
Reconciles Python (Pandas) metrics against SQL query outputs using an in-memory
SQLite database mirroring our Oracle SQL schema (loan_grade_ref, loan_applications,
and both summary views). Also checks cleaned CSV integrity for Power BI ingestion.
"""

import json
import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "processed" / "cleaned_loan_data.csv"
PYTHON_METRICS_PATH = BASE_DIR / "outputs" / "python_metrics.json"
VALIDATION_OUTPUT_PATH = BASE_DIR / "outputs" / "validation_results.json"


GRADE_REF_ROWS = [
    ("A", "Low Risk", "Prime credit profile with lowest interest rates"),
    ("B", "Low-Medium", "Strong credit profile with low historical defaults"),
    ("C", "Medium Risk", "Average credit profile with moderate default exposure"),
    ("D", "Elevated", "Subprime profile with noticeably higher default rates"),
    ("E", "High Risk", "High interest tier with elevated default likelihood"),
    ("F", "Very High", "Severe credit risk requiring strict underwriting"),
    ("G", "Critical", "Highest risk grade with extreme default rates"),
]


def run_validation() -> dict:
    df = pd.read_csv(CSV_PATH)
    with open(PYTHON_METRICS_PATH, "r", encoding="utf-8") as f:
        py_metrics = json.load(f)

    # Load cleaned CSV into SQLite mirror of Oracle schema
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE loan_grade_ref (
            loan_grade TEXT PRIMARY KEY,
            risk_tier TEXT NOT NULL,
            grade_description TEXT NOT NULL
        )
        """
    )
    cur.executemany("INSERT INTO loan_grade_ref VALUES (?, ?, ?)", GRADE_REF_ROWS)

    df.to_sql("loan_applications", conn, if_exists="replace", index=False)

    # Create views mirroring sql/04_views.sql
    cur.execute(
        """
        CREATE VIEW vw_loan_grade_summary AS
        SELECT
            l.loan_grade,
            g.risk_tier,
            COUNT(*) AS total_applications,
            SUM(l.loan_amnt) AS total_loan_amount,
            ROUND(AVG(l.loan_amnt), 2) AS avg_loan_amount,
            ROUND(AVG(l.loan_int_rate), 2) AS avg_interest_rate,
            SUM(CASE WHEN l.loan_status = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
            ROUND(SUM(CASE WHEN l.loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
        FROM loan_applications l
        JOIN loan_grade_ref g ON l.loan_grade = g.loan_grade
        GROUP BY l.loan_grade, g.risk_tier
        """
    )

    cur.execute(
        """
        CREATE VIEW vw_loan_purpose_risk_summary AS
        SELECT
            loan_intent,
            income_group,
            COUNT(*) AS total_applications,
            SUM(loan_amnt) AS total_loan_amount,
            SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
            ROUND(SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
        FROM loan_applications
        GROUP BY loan_intent, income_group
        """
    )

    # Overall KPI check via SQL
    sql_kpis = pd.read_sql_query(
        """
        SELECT
            COUNT(*) AS total_loan_applications,
            SUM(loan_amnt) AS total_loan_amount,
            ROUND(AVG(loan_amnt), 2) AS average_loan_amount,
            SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
            SUM(CASE WHEN loan_status = 0 THEN 1 ELSE 0 END) AS non_defaulted_loans,
            ROUND(SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
        FROM loan_applications
        """,
        conn,
    ).iloc[0].to_dict()

    sql_grade = pd.read_sql_query(
        "SELECT * FROM vw_loan_grade_summary ORDER BY loan_grade", conn
    ).to_dict(orient="records")

    sql_purpose = pd.read_sql_query(
        """
        SELECT
            loan_intent,
            COUNT(*) AS total_loans,
            SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
            SUM(loan_amnt) AS total_loan_amount,
            ROUND(AVG(loan_amnt), 2) AS avg_loan_amount,
            ROUND(SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
        FROM loan_applications
        GROUP BY loan_intent
        ORDER BY default_rate_pct DESC
        """,
        conn,
    ).to_dict(orient="records")

    conn.close()

    py_kpis = py_metrics["kpis"]
    checks = [
        {
            "metric": "Total Loan Applications",
            "python_value": int(py_kpis["total_loan_applications"]),
            "sql_value": int(sql_kpis["total_loan_applications"]),
            "match": int(py_kpis["total_loan_applications"]) == int(sql_kpis["total_loan_applications"]),
        },
        {
            "metric": "Total Loan Amount ($)",
            "python_value": int(py_kpis["total_loan_amount"]),
            "sql_value": int(sql_kpis["total_loan_amount"]),
            "match": int(py_kpis["total_loan_amount"]) == int(sql_kpis["total_loan_amount"]),
        },
        {
            "metric": "Defaulted Loans",
            "python_value": int(py_kpis["defaulted_loans"]),
            "sql_value": int(sql_kpis["defaulted_loans"]),
            "match": int(py_kpis["defaulted_loans"]) == int(sql_kpis["defaulted_loans"]),
        },
        {
            "metric": "Non-Defaulted Loans",
            "python_value": int(py_kpis["non_defaulted_loans"]),
            "sql_value": int(sql_kpis["non_defaulted_loans"]),
            "match": int(py_kpis["non_defaulted_loans"]) == int(sql_kpis["non_defaulted_loans"]),
        },
        {
            "metric": "Default Rate (%)",
            "python_value": float(py_kpis["default_rate_pct"]),
            "sql_value": float(sql_kpis["default_rate_pct"]),
            "match": float(py_kpis["default_rate_pct"]) == float(sql_kpis["default_rate_pct"]),
        },
        {
            "metric": "Average Loan Amount ($)",
            "python_value": float(py_kpis["average_loan_amount"]),
            "sql_value": float(sql_kpis["average_loan_amount"]),
            "match": float(py_kpis["average_loan_amount"]) == float(sql_kpis["average_loan_amount"]),
        },
        {
            "metric": "Missing Values in Cleaned CSV",
            "python_value": int(df.isnull().sum().sum()),
            "sql_value": 0,
            "match": int(df.isnull().sum().sum()) == 0,
        },
        {
            "metric": "Duplicate loan_id Count",
            "python_value": int(df["loan_id"].duplicated().sum()),
            "sql_value": 0,
            "match": int(df["loan_id"].duplicated().sum()) == 0,
        },
    ]

    # Reconcile grade counts
    py_grade_map = {r["loan_grade"]: r for r in py_metrics["by_grade"]}
    grade_matches = all(
        int(g["total_applications"]) == int(py_grade_map[g["loan_grade"]]["total_loans"])
        and int(g["defaulted_loans"]) == int(py_grade_map[g["loan_grade"]]["defaulted_loans"])
        and float(g["default_rate_pct"]) == float(py_grade_map[g["loan_grade"]]["default_rate_pct"])
        for g in sql_grade
    )
    checks.append({
        "metric": "All 7 Loan Grades (Counts, Defaults, Rates)",
        "python_value": "7 grades matched",
        "sql_value": "7 grades matched" if grade_matches else "MISMATCH",
        "match": grade_matches,
    })

    # Reconcile purpose counts
    py_purpose_map = {r["loan_intent"]: r for r in py_metrics["by_purpose"]}
    purpose_matches = all(
        int(p["total_loans"]) == int(py_purpose_map[p["loan_intent"]]["total_loans"])
        and int(p["defaulted_loans"]) == int(py_purpose_map[p["loan_intent"]]["defaulted_loans"])
        and float(p["default_rate_pct"]) == float(py_purpose_map[p["loan_intent"]]["default_rate_pct"])
        for p in sql_purpose
    )
    checks.append({
        "metric": "All 6 Loan Purposes (Counts, Defaults, Rates)",
        "python_value": "6 purposes matched",
        "sql_value": "6 purposes matched" if purpose_matches else "MISMATCH",
        "match": purpose_matches,
    })

    all_passed = all(c["match"] for c in checks)
    report = {
        "all_checks_passed": all_passed,
        "checks": checks,
        "note": (
            "SQL queries were executed against an in-memory SQLite mirror of the Oracle SQL "
            "schema (loan_grade_ref, loan_applications, vw_loan_grade_summary, "
            "vw_loan_purpose_risk_summary) to verify exact record counts and arithmetic. "
            "Oracle SQL scripts in sql/ use standard Oracle syntax ready for Oracle 19c/21c/23c."
        ),
    }

    with open(VALIDATION_OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    for c in checks:
        status = "PASS" if c["match"] else "FAIL"
        print(f"[{status}] {c['metric']}: Python={c['python_value']} | SQL={c['sql_value']}")

    if not all_passed:
        raise SystemExit("Validation failed! Check outputs/validation_results.json")
    print("\nAll reconciliation checks PASSED (100% match).")
    return report


if __name__ == "__main__":
    run_validation()
