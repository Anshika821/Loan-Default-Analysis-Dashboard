"""
End-to-end validation test suite for Loan Default Analysis and Dashboard.
Uses Python's built-in unittest module so it runs with zero extra dependencies.
"""

import json
import re
import sqlite3
import unittest
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_CSV = BASE_DIR / "data" / "raw" / "credit_risk_dataset.csv"
CLEAN_CSV = BASE_DIR / "data" / "processed" / "cleaned_loan_data.csv"
METRICS_JSON = BASE_DIR / "outputs" / "python_metrics.json"
VALIDATION_JSON = BASE_DIR / "outputs" / "validation_results.json"
CHARTS_DIR = BASE_DIR / "outputs" / "charts"
DAX_FILE = BASE_DIR / "powerbi" / "dax_measures.dax"
THEME_FILE = BASE_DIR / "powerbi" / "powerbi_theme.json"
PREVIEW_HTML = BASE_DIR / "powerbi" / "dashboard_preview.html"


class TestLoanDefaultPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.df_raw = pd.read_csv(RAW_CSV)
        cls.df_clean = pd.read_csv(CLEAN_CSV)
        with open(METRICS_JSON, "r", encoding="utf-8") as f:
            cls.metrics = json.load(f)
        with open(VALIDATION_JSON, "r", encoding="utf-8") as f:
            cls.validation = json.load(f)

    def test_01_raw_and_cleaned_datasets_exist_and_valid(self) -> None:
        self.assertEqual(len(self.df_raw), 32581)
        self.assertEqual(len(self.df_clean), 32411)
        self.assertEqual(self.df_clean.isnull().sum().sum(), 0)
        self.assertEqual(self.df_clean["loan_id"].duplicated().sum(), 0)
        self.assertLessEqual(self.df_clean["person_age"].max(), 100)
        self.assertLessEqual(self.df_clean["person_emp_length"].max(), 60)

    def test_02_all_five_charts_generated(self) -> None:
        expected_charts = [
            "01_loan_status_distribution.png",
            "02_loan_amount_distribution.png",
            "03_defaults_by_grade.png",
            "04_defaults_by_purpose.png",
            "05_income_wise_loan_analysis.png",
        ]
        for filename in expected_charts:
            path = CHARTS_DIR / filename
            self.assertTrue(path.exists(), f"Missing chart: {path}")
            self.assertGreater(path.stat().st_size, 10000, f"Chart too small: {path}")
            with open(path, "rb") as f:
                self.assertEqual(f.read(8), b"\x89PNG\r\n\x1a\n", f"Invalid PNG header: {path}")

    def test_03_sql_all_analysis_queries_and_views(self) -> None:
        conn = sqlite3.connect(":memory:")
        cur = conn.cursor()
        cur.execute(
            "CREATE TABLE loan_grade_ref (loan_grade TEXT PRIMARY KEY, risk_tier TEXT, grade_description TEXT)"
        )
        cur.executemany(
            "INSERT INTO loan_grade_ref VALUES (?, ?, ?)",
            [
                ("A", "Low Risk", "Prime"),
                ("B", "Low-Medium", "Strong"),
                ("C", "Medium Risk", "Average"),
                ("D", "Elevated", "Subprime"),
                ("E", "High Risk", "Elevated default"),
                ("F", "Very High", "Severe risk"),
                ("G", "Critical", "Extreme risk"),
            ],
        )
        self.df_clean.to_sql("loan_applications", conn, if_exists="replace", index=False)

        # Views matching sql/04_views.sql
        cur.execute(
            """
            CREATE VIEW vw_loan_grade_summary AS
            SELECT
                l.loan_grade, g.risk_tier,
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
                loan_intent, income_group,
                COUNT(*) AS total_applications,
                SUM(loan_amnt) AS total_loan_amount,
                SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
                ROUND(SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS default_rate_pct
            FROM loan_applications
            GROUP BY loan_intent, income_group
            """
        )

        # Query 1: Portfolio KPIs
        kpi_row = pd.read_sql_query(
            """
            SELECT COUNT(*) AS apps, SUM(loan_amnt) AS amt,
                   SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) AS defs
            FROM loan_applications
            """,
            conn,
        ).iloc[0]
        self.assertEqual(int(kpi_row["apps"]), self.metrics["kpis"]["total_loan_applications"])
        self.assertEqual(int(kpi_row["amt"]), self.metrics["kpis"]["total_loan_amount"])
        self.assertEqual(int(kpi_row["defs"]), self.metrics["kpis"]["defaulted_loans"])

        # Query 5: GROUP BY + HAVING (>1000 defaults)
        high_risk_purposes = pd.read_sql_query(
            """
            SELECT loan_intent, SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) AS defaulted_loans
            FROM loan_applications
            GROUP BY loan_intent
            HAVING SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) > 1000
            """,
            conn,
        )
        self.assertEqual(len(high_risk_purposes), 4)

        # Query 6: Income group CASE segmentation
        income_df = pd.read_sql_query(
            """
            SELECT income_group,
                   CASE
                       WHEN SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) >= 25 THEN 'High Risk Segment'
                       WHEN SUM(CASE WHEN loan_status = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) >= 15 THEN 'Moderate Risk Segment'
                       ELSE 'Low Risk Segment'
                   END AS segment_risk_flag
            FROM loan_applications
            WHERE person_income > 0
            GROUP BY income_group
            """,
            conn,
        )
        self.assertEqual(len(income_df), 4)

        # Query 7: Views return expected row counts
        v1 = pd.read_sql_query("SELECT * FROM vw_loan_grade_summary", conn)
        v2 = pd.read_sql_query("SELECT * FROM vw_loan_purpose_risk_summary", conn)
        self.assertEqual(len(v1), 7)
        self.assertEqual(len(v2), 24)
        conn.close()

    def test_04_reconciliation_report_all_passed(self) -> None:
        self.assertTrue(self.validation["all_checks_passed"])
        self.assertGreaterEqual(len(self.validation["checks"]), 10)

    def test_05_powerbi_resources_and_preview_valid(self) -> None:
        # Validate theme JSON
        with open(THEME_FILE, "r", encoding="utf-8") as f:
            theme = json.load(f)
        self.assertIn("dataColors", theme)
        self.assertIn("visualStyles", theme)

        # Validate every column referenced in dax_measures.dax exists in cleaned CSV
        dax_text = DAX_FILE.read_text(encoding="utf-8")
        referenced_cols = re.findall(r"cleaned_loan_data\[([a-zA-Z0-9_]+)\]", dax_text)
        self.assertGreater(len(referenced_cols), 0)
        for col in referenced_cols:
            self.assertIn(col, self.df_clean.columns, f"DAX column missing in CSV: {col}")

        # Validate HTML preview embeds cube matching total 32,411 rows
        html_text = PREVIEW_HTML.read_text(encoding="utf-8")
        match = re.search(r"const CUBE = (\[.*?\]);", html_text, flags=re.DOTALL)
        self.assertIsNotNone(match, "CUBE JSON not found in dashboard_preview.html")
        cube = json.loads(match.group(1))
        self.assertEqual(sum(r["apps"] for r in cube), 32411)
        self.assertEqual(sum(r["defaults"] for r in cube), 7089)
        self.assertEqual(sum(r["amount"] for r in cube), 310937900)


if __name__ == "__main__":
    unittest.main()
