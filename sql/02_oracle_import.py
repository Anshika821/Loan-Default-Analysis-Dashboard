"""
Oracle SQL CSV Importer using python-oracledb
----------------------------------------------
Alternative to SQL*Loader for importing data/processed/cleaned_loan_data.csv
into the Oracle LOAN_APPLICATIONS table in batches.

Configure connection details via environment variables before running:
  set ORACLE_USER=your_user
  set ORACLE_PASSWORD=your_password
  set ORACLE_DSN=localhost:1521/XEPDB1
"""

import csv
import os
from pathlib import Path
import oracledb


BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "processed" / "cleaned_loan_data.csv"


def load_csv_to_oracle() -> None:
    user = os.environ.get("ORACLE_USER")
    password = os.environ.get("ORACLE_PASSWORD")
    dsn = os.environ.get("ORACLE_DSN", "localhost:1521/XEPDB1")

    if not user or not password:
        raise SystemExit(
            "Please set ORACLE_USER and ORACLE_PASSWORD environment variables."
        )

    insert_sql = """
        INSERT INTO loan_applications (
            loan_id, person_age, person_income, person_home_ownership,
            person_emp_length, loan_intent, loan_grade, loan_amnt,
            loan_int_rate, loan_status, loan_percent_income,
            cb_person_default_on_file, cb_person_cred_hist_length,
            loan_status_label, income_group, loan_amount_band
        ) VALUES (
            :1, :2, :3, :4, :5, :6, :7, :8,
            :9, :10, :11, :12, :13, :14, :15, :16
        )
    """

    rows = []
    with open(CSV_PATH, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append((
                int(r["loan_id"]),
                int(r["person_age"]),
                int(r["person_income"]),
                r["person_home_ownership"],
                float(r["person_emp_length"]),
                r["loan_intent"],
                r["loan_grade"],
                int(r["loan_amnt"]),
                float(r["loan_int_rate"]),
                int(r["loan_status"]),
                float(r["loan_percent_income"]),
                r["cb_person_default_on_file"],
                int(r["cb_person_cred_hist_length"]),
                r["loan_status_label"],
                r["income_group"],
                r["loan_amount_band"],
            ))

    with oracledb.connect(user=user, password=password, dsn=dsn) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE loan_applications")
            cur.executemany(insert_sql, rows, batcherrors=False)
        conn.commit()
    print(f"Successfully loaded {len(rows):,} rows into LOAN_APPLICATIONS.")


if __name__ == "__main__":
    load_csv_to_oracle()
