# Business Insights & Recommendations

All insights below are derived directly from the cleaned dataset (`32,411` loan applications totaling `$310,937,900`).

---

## 1. Portfolio Snapshot
- **Overall Default Rate:** Out of `32,411` loans, `7,089` defaulted (**21.87%**), while `25,322` were non-defaulted (**78.13%**).
- **Typical Loan Size:** The average loan amount is **$9,593.59** (median **$8,000.00**), and the average interest rate across the portfolio is **11.02%**.

---

## 2. Key Findings

### Finding 1: Sharp Default Spike Starting at Loan Grade D
- Grades **A (`9.96%`)**, **B (`16.32%`)**, and **C (`20.76%`)** stay below the portfolio average default rate (`21.87%`) and make up **84.9%** (`27,523` of `32,411`) of all applications.
- At **Grade D**, the default rate nearly triples from Grade C to **59.06%** (`2,138` defaults out of `3,620` loans), climbing further in **E (`64.49%`)**, **F (`70.54%`)**, and **G (`98.44%`, 63 of 64 loans)**.
- **Takeaway:** Grades D–G represent only `15.1%` of application volume (`4,888` loans) but account for **42.2%** (`2,992` of `7,089`) of all defaults.

### Finding 2: Debt Consolidation, Medical, and Home Improvement Carry Highest Purpose Risk
- **Debt Consolidation (`28.68%`)**, **Medical (`26.76%`)**, and **Home Improvement (`26.15%`)** have the highest default rates.
- **Venture (`14.86%`)** and **Education (`17.26%`)** perform significantly better, despite having the largest (`Education`: `6,409` loans) or comparable average loan sizes.

### Finding 3: Lower-Income Borrowers Default at Nearly 5x the Rate of High-Income Borrowers
- **Low (`<35K`)** income borrowers default at **45.10%** (`2,789` defaults out of `6,184` loans), even though their average loan size is the smallest (**$5,915.29**).
- Default risk falls steadily as income rises: **Lower-Middle (`35K-55K`)** at **22.29%**, **Upper-Middle (`55K-85K`)** at **15.77%**, and **High (`85K+`)** at **9.04%** (despite taking the largest average loans at **$13,371.73**).

### Finding 4: Home Ownership Strongly Signals Repayment Stability
- **Renters** (`16,375` loans) have a **31.62%** default rate (`5,177` defaults).
- **Mortgage** holders (`13,367` loans) default at **12.62%**, and **Homeowners (`Own`)** (`2,563` loans) default at just **7.49%**.

---

## 3. Practical Recommendations
1. **Tighten Underwriting on Grades D–G:** Require stricter debt-to-income (`loan_percent_income`) thresholds, verified employment history, or collateral for Grades D through G—especially Grade D, which carries the highest absolute default count (`2,138`).
2. **Focus Risk Reviews on Low-Income Renters Seeking Debt Consolidation or Medical Loans:** Combining low income (`<35K`), renting status, and Debt Consolidation/Medical purpose flags a high-concentration default segment.
3. **Expand Prime Growth in Education & Venture Segments:** High-grade (`A`–`B`) Education and Venture borrowers exhibit low default rates (`14.86%`–`17.26%`) and strong portfolio volume.
