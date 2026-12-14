# Power BI Interactive Dashboard Build Guide

This guide explains how to assemble and save `Loan_Default_Dashboard.pbix` in Microsoft Power BI Desktop using the cleaned dataset, theme file, and DAX measures in this folder.

## 1. Connect Data & Import Theme
1. Open **Microsoft Power BI Desktop**.
2. Click **Get Data -> Text/CSV** and select `data/processed/cleaned_loan_data.csv`.
3. Verify column types in Power Query (especially `loan_id` Whole Number, `person_emp_length` Decimal, `loan_int_rate` Decimal, `loan_amnt` Whole Number, `loan_status` Whole Number) and click **Close & Apply**.
4. Go to **View -> Themes -> Browse for themes** and select `powerbi/powerbi_theme.json`.

## 2. Create DAX Measures
Create a dedicated `_Measures` table (or add measures to `cleaned_loan_data`) using all formulas from [dax_measures.dax](dax_measures.dax). Apply these display formats:
- `Total Loan Applications`: Whole number (`#,##0`) -> expected **32,411**
- `Total Loan Amount`: Currency (`$#,##0`) -> expected **$310,937,900**
- `Defaulted Loans`: Whole number (`#,##0`) -> expected **7,089**
- `Default Rate`: Percentage (`0.00%`) -> expected **21.87%**
- `Average Loan Amount`: Currency (`$#,##0.00`) -> expected **$9,593.59**

## 3. Configure the 2 Hierarchies (for Drill-Downs)
In the **Data** pane, create two simple hierarchies:
1. **Risk Grade Hierarchy** (right-click `loan_grade` -> *Create hierarchy*):
   - Level 1: `loan_grade`
   - Level 2: `loan_intent`
   - Level 3: `person_home_ownership`
2. **Borrower Income Hierarchy** (right-click `income_group` -> *Create hierarchy*):
   - Level 1: `income_group`
   - Level 2: `loan_amount_band`
   - Level 3: `loan_status_label`

## 4. Page Layout (Single Clean Executive Page)

### Top Row — 5 KPI Cards
1. **Total Loan Applications** (`32,411`)
2. **Total Loan Amount** (`$310.94M` / `$310,937,900`)
3. **Defaulted Loans** (`7,089`)
4. **Default Rate** (`21.87%`)
5. **Average Loan Amount** (`$9,593.59`)

### Left / Top Strip — 4 Interactive Slicers
1. **Loan Grade** (`loan_grade`, horizontal tile or dropdown)
2. **Loan Purpose** (`loan_intent`, dropdown)
3. **Loan Status** (`loan_status_label`, tile: `Non-Default` / `Default`)
4. **Income Group** (`income_group`, dropdown)

### Main Canvas — 5 Charts (with 2 Drill-Downs Enabled)
1. **Loan Applications by Status** (*Donut Chart*):
   - Legend: `loan_status_label` | Values: `[Total Loan Applications]`
2. **Loan Defaults by Grade (Drill-Down #1)** (*Line and Clustered Column Chart*):
   - X-axis: **Risk Grade Hierarchy** (`loan_grade` -> `loan_intent` -> `person_home_ownership`)
   - Column Y-axis: `[Defaulted Loans]` | Line Y-axis: `[Default Rate]`
   - Turn on Drill Mode (`↓` icon) so users can drill from Grade (e.g., Grade D) into Loan Purpose and Home Ownership.
3. **Defaults by Loan Purpose** (*Clustered Bar Chart*):
   - Y-axis: `loan_intent` | X-axis: `[Default Rate]` (or `[Defaulted Loans]`) | Tooltips: `[Total Loan Applications]`, `[Defaulted Loans]`
4. **Loan Amount Distribution (Drill-Down #2)** (*Clustered Column Chart*):
   - X-axis: **Borrower Income Hierarchy** or `loan_amount_band` (with drill-down `income_group` -> `loan_amount_band` -> `loan_status_label`)
   - Y-axis: `[Total Loan Applications]` | Legend: `loan_status_label`
5. **Default vs Non-Default Comparison** (*Clustered Bar Chart or Matrix Table*):
   - Y-axis: `income_group` | X-axis: `[Total Loan Applications]` | Legend: `loan_status_label`
   - Tooltips: `[Average Loan Amount]`, `[Default Rate]`

## 5. Save & Verify
1. Save the file as `powerbi/Loan_Default_Dashboard.pbix`.
2. With all slicers cleared, confirm the 5 KPI Cards match the Python and Oracle SQL validation figures in `docs/validation_report.md` (`32,411` applications, `$310,937,900` total amount, `7,089` defaults, `21.87%` default rate, `$9,593.59` average loan amount).
