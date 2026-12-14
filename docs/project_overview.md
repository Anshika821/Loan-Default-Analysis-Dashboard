# Project Overview: Loan Default Analysis and Dashboard

## 1. Business Context & Domain
**Domain:** Banking and Finance (Retail Credit Risk Analytics)

Lending institutions face a core challenge: approving creditworthy borrowers to grow interest revenue while minimizing financial losses from loan defaults. Analyzing historical loan applications helps credit risk teams identify which borrower profiles, loan grades, loan purposes, and income brackets drive defaults.

## 2. Project Objectives
1. **Inspect & Clean Raw Loan Data (Python):** Load raw loan application records, resolve missing values, duplicates, and impossible outliers, standardize categories, and export a clean analytical dataset.
2. **Explore Patterns & Drivers (EDA):** Quantify portfolio-level KPIs and visualize loan status, loan amount distributions, grade-level risk, purpose-level risk, and income-wise trends.
3. **Store & Query in Relational SQL (Oracle SQL):** Design a clean two-table schema (`loan_grade_ref` and `loan_applications`), import the cleaned CSV, and write business queries and reusable SQL views.
4. **Build an Interactive Dashboard (Power BI):** Present executive KPIs, visual breakdowns, cross-filtering slicers, and drill-downs in an easy-to-navigate dashboard.
5. **Reconcile & Document:** Verify that Python, SQL, and Power BI report identical counts, totals, and default rates, and organize everything into a GitHub-ready portfolio repository.

## 3. End-to-End Architecture

```text
+-----------------------------------+
|  Raw Public Dataset (CSV)         |
|  data/raw/credit_risk_dataset.csv |
|  (32,581 rows x 12 columns)       |
+-----------------+-----------------+
                  |
                  v
+-----------------------------------+
|  Phase 2: Python (Pandas/Seaborn) |
|  - Deduplicate & fix outliers     |
|  - Impute missing values          |
|  - Clean categories & derive bands|
|  - Generate 5 EDA charts          |
+-----------------+-----------------+
                  |
                  v
+-----------------------------------+
|  Cleaned Analytical Dataset       |
|  data/processed/cleaned_loan_data.csv
|  (32,411 rows x 16 columns)       |
+--------+-----------------+--------+
         |                 |
         v                 v
+-----------------+  +----------------------------+
| Phase 3:        |  | Phase 4:                   |
| Oracle SQL      |  | Microsoft Power BI         |
| - 2 Tables      |  | - PBIP Project + DAX       |
| - SQL*Loader /  |  | - 5 KPI Cards & 5 Charts   |
|   oracledb load |  | - 4 Slicers & 2 Drill-downs|
| - 2 Views       |  +-------------+--------------+
+--------+--------+                |
         |                         |
         +------------+------------+
                      v
+-----------------------------------+
|  Phase 5: Validation & QA         |
|  src/validate_reconciliation.py   |
|  (100% count & metric match)      |
+-----------------------------------+
```

## 4. Tools & Technologies Used
- **Python 3.13:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `jupyter`, `oracledb`
- **Oracle SQL:** DDL (`CREATE TABLE`), SQL*Loader (`.ctl`) & `python-oracledb` batch loading, `SELECT`, `WHERE`, `GROUP BY`, `HAVING`, `CASE`, `JOIN`, `CREATE OR REPLACE VIEW`
- **Microsoft Power BI:** Power BI Project (`.pbip`), DAX Measures, Interactive Slicers, and Hierarchy Drill-Downs
