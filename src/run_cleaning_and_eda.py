"""
Loan Default Analysis - Phase 2: Data Cleaning and Exploratory Data Analysis (EDA)
---------------------------------------------------------------------------------
This script loads the raw credit risk dataset, inspects and resolves data quality
issues (duplicates, missing values, impossible outliers, categorical formatting),
exports the cleaned dataset to CSV, generates 5 EDA charts, and saves exact summary
metrics to JSON for downstream SQL and Power BI reconciliation.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


# Configure clean, beginner-friendly visual style
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 120
plt.rcParams["axes.titlesize"] = 13
plt.rcParams["axes.labelsize"] = 10


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "credit_risk_dataset.csv"
PROCESSED_DATA_PATH = BASE_DIR / "data" / "processed" / "cleaned_loan_data.csv"
CHARTS_DIR = BASE_DIR / "outputs" / "charts"
METRICS_PATH = BASE_DIR / "outputs" / "python_metrics.json"


INTENT_MAP = {
    "EDUCATION": "Education",
    "MEDICAL": "Medical",
    "VENTURE": "Venture",
    "PERSONAL": "Personal",
    "DEBTCONSOLIDATION": "Debt Consolidation",
    "HOMEIMPROVEMENT": "Home Improvement",
}

HOME_OWNERSHIP_MAP = {
    "RENT": "Rent",
    "MORTGAGE": "Mortgage",
    "OWN": "Own",
    "OTHER": "Other",
}

PRIOR_DEFAULT_MAP = {
    "Y": "Yes",
    "N": "No",
}


def assign_income_group(income: float) -> str:
    """Categorize annual borrower income into four readable brackets."""
    if income < 35000:
        return "Low (<35K)"
    if income < 55000:
        return "Lower-Middle (35K-55K)"
    if income < 85000:
        return "Upper-Middle (55K-85K)"
    return "High (85K+)"


def assign_loan_amount_band(amount: float) -> str:
    """Categorize loan amount into four readable brackets."""
    if amount < 5000:
        return "Small (<5K)"
    if amount < 10000:
        return "Medium (5K-10K)"
    if amount < 20000:
        return "Large (10K-20K)"
    return "Very Large (20K+)"


def clean_dataset(raw_path: Path) -> tuple[pd.DataFrame, dict]:
    """Load raw CSV, apply cleaning rules, and return cleaned DataFrame + audit metrics."""
    df_raw = pd.read_csv(raw_path)

    audit = {
        "raw_row_count": int(len(df_raw)),
        "raw_col_count": int(df_raw.shape[1]),
        "raw_missing_values": {k: int(v) for k, v in df_raw.isnull().sum().items()},
        "duplicate_rows_found": int(df_raw.duplicated().sum()),
        "age_outliers_removed": int((df_raw["person_age"] > 100).sum()),
        "emp_length_outliers_flagged": int((df_raw["person_emp_length"] > 60).sum()),
    }

    # 1. Remove exact duplicate rows
    df = df_raw.drop_duplicates().copy()
    audit["rows_after_dedup"] = int(len(df))

    # 2. Remove biologically implausible borrower ages (> 100 years, e.g., 123 and 144)
    df = df[df["person_age"] <= 100].copy()
    audit["rows_after_age_filter"] = int(len(df))

    # 3. Treat impossible employment lengths (> 60 years, e.g., 123 yrs at age 21-22) as missing
    df.loc[df["person_emp_length"] > 60, "person_emp_length"] = np.nan

    # 4. Handle missing values
    # - Employment length: impute with overall median (robust to right skew)
    emp_median = round(float(df["person_emp_length"].median()), 1)
    df["person_emp_length"] = df["person_emp_length"].fillna(emp_median)
    audit["emp_length_imputed_value"] = emp_median

    # - Interest rate: impute with median interest rate of each loan grade
    grade_rate_medians = (
        df.groupby("loan_grade")["loan_int_rate"].median().round(2).to_dict()
    )
    df["loan_int_rate"] = df["loan_int_rate"].fillna(
        df.groupby("loan_grade")["loan_int_rate"].transform("median")
    )
    audit["grade_int_rate_medians"] = {
        k: round(float(v), 2) for k, v in grade_rate_medians.items()
    }

    # 5. Standardize data types and rounding
    df["person_age"] = df["person_age"].astype(int)
    df["person_income"] = df["person_income"].astype(int)
    df["person_emp_length"] = df["person_emp_length"].round(1)
    df["loan_amnt"] = df["loan_amnt"].astype(int)
    df["loan_int_rate"] = df["loan_int_rate"].round(2)
    df["loan_status"] = df["loan_status"].astype(int)
    df["loan_percent_income"] = df["loan_percent_income"].round(4)
    df["cb_person_cred_hist_length"] = df["cb_person_cred_hist_length"].astype(int)

    # 6. Clean categorical columns
    df["person_home_ownership"] = (
        df["person_home_ownership"].str.strip().str.upper().map(HOME_OWNERSHIP_MAP)
    )
    df["loan_intent"] = (
        df["loan_intent"].str.strip().str.upper().map(INTENT_MAP)
    )
    df["loan_grade"] = df["loan_grade"].str.strip().str.upper()
    df["cb_person_default_on_file"] = (
        df["cb_person_default_on_file"].str.strip().str.upper().map(PRIOR_DEFAULT_MAP)
    )

    # 7. Add beginner-friendly derived columns for SQL & Power BI reporting
    df["loan_status_label"] = df["loan_status"].map({0: "Non-Default", 1: "Default"})
    df["income_group"] = df["person_income"].apply(assign_income_group)
    df["loan_amount_band"] = df["loan_amnt"].apply(assign_loan_amount_band)

    # Add deterministic 1-based loan_id as primary key
    df = df.reset_index(drop=True)
    df.insert(0, "loan_id", range(1, len(df) + 1))

    audit["cleaned_row_count"] = int(len(df))
    audit["cleaned_col_count"] = int(df.shape[1])
    audit["cleaned_missing_values"] = {k: int(v) for k, v in df.isnull().sum().items()}
    audit["cleaned_duplicates"] = int(df.duplicated().sum())

    return df, audit


def generate_charts(df: pd.DataFrame, charts_dir: Path) -> None:
    """Create and save the 5 required EDA visualizations."""
    charts_dir.mkdir(parents=True, exist_ok=True)

    # 1. Loan Status Distribution
    fig, ax = plt.subplots(figsize=(7, 4.5))
    status_counts = df["loan_status_label"].value_counts().reindex(["Non-Default", "Default"])
    colors = ["#2E86AB", "#D9534F"]
    bars = ax.bar(status_counts.index, status_counts.values, color=colors, width=0.5)
    total = len(df)
    for bar in bars:
        val = bar.get_height()
        pct = (val / total) * 100
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + total * 0.015,
            f"{val:,}\n({pct:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_title("Loan Status Distribution (Non-Default vs Default)")
    ax.set_ylabel("Number of Loan Applications")
    ax.set_ylim(0, status_counts.max() * 1.18)
    plt.tight_layout()
    plt.savefig(charts_dir / "01_loan_status_distribution.png")
    plt.close(fig)

    # 2. Loan Amount Distribution
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.histplot(
        data=df,
        x="loan_amnt",
        hue="loan_status_label",
        bins=30,
        kde=True,
        palette={"Non-Default": "#2E86AB", "Default": "#D9534F"},
        alpha=0.55,
        ax=ax,
    )
    ax.axvline(df["loan_amnt"].mean(), color="#1B4F72", linestyle="--", linewidth=1.4, label=f"Mean: ${df['loan_amnt'].mean():,.0f}")
    ax.axvline(df["loan_amnt"].median(), color="#117A65", linestyle=":", linewidth=1.6, label=f"Median: ${df['loan_amnt'].median():,.0f}")
    ax.set_title("Loan Amount Distribution by Loan Status")
    ax.set_xlabel("Loan Amount ($)")
    ax.set_ylabel("Number of Loans")
    ax.legend()
    plt.tight_layout()
    plt.savefig(charts_dir / "02_loan_amount_distribution.png")
    plt.close(fig)

    # 3. Loan Defaults by Grade
    grade_summary = (
        df.groupby("loan_grade")
        .agg(total_loans=("loan_id", "count"), defaults=("loan_status", "sum"))
        .assign(default_rate=lambda x: (x["defaults"] / x["total_loans"]) * 100)
        .sort_index()
    )
    fig, ax1 = plt.subplots(figsize=(8.5, 4.8))
    bars = ax1.bar(
        grade_summary.index,
        grade_summary["default_rate"],
        color=sns.color_palette("YlOrRd", n_colors=len(grade_summary)),
        width=0.58,
    )
    for bar, (_, row) in zip(bars, grade_summary.iterrows()):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.2,
            f"{row['default_rate']:.1f}%\n({int(row['defaults']):,}/{int(row['total_loans']):,})",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )
    ax1.set_title("Loan Default Rate and Volume by Loan Grade")
    ax1.set_xlabel("Loan Grade (A = Lowest Risk, G = Highest Risk)")
    ax1.set_ylabel("Default Rate (%)")
    ax1.set_ylim(0, grade_summary["default_rate"].max() * 1.22)
    plt.tight_layout()
    plt.savefig(charts_dir / "03_defaults_by_grade.png")
    plt.close(fig)

    # 4. Loan Defaults by Purpose
    purpose_summary = (
        df.groupby("loan_intent")
        .agg(total_loans=("loan_id", "count"), defaults=("loan_status", "sum"))
        .assign(default_rate=lambda x: (x["defaults"] / x["total_loans"]) * 100)
        .sort_values("default_rate", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars = ax.barh(
        purpose_summary.index,
        purpose_summary["default_rate"],
        color="#3B7A9E",
        height=0.55,
    )
    for bar, (_, row) in zip(bars, purpose_summary.iterrows()):
        ax.text(
            bar.get_width() + 0.5,
            bar.get_y() + bar.get_height() / 2,
            f"{row['default_rate']:.1f}% ({int(row['defaults']):,} defaults)",
            va="center",
            ha="left",
            fontsize=9,
        )
    ax.set_title("Loan Default Rate by Loan Purpose")
    ax.set_xlabel("Default Rate (%)")
    ax.set_ylabel("Loan Purpose")
    ax.set_xlim(0, purpose_summary["default_rate"].max() * 1.32)
    plt.tight_layout()
    plt.savefig(charts_dir / "04_defaults_by_purpose.png")
    plt.close(fig)

    # 5. Income-wise Loan Analysis
    income_order = [
        "Low (<35K)",
        "Lower-Middle (35K-55K)",
        "Upper-Middle (55K-85K)",
        "High (85K+)",
    ]
    income_summary = (
        df.groupby("income_group")
        .agg(
            total_loans=("loan_id", "count"),
            defaults=("loan_status", "sum"),
            avg_loan_amnt=("loan_amnt", "mean"),
        )
        .assign(default_rate=lambda x: (x["defaults"] / x["total_loans"]) * 100)
        .reindex(income_order)
    )
    fig, ax1 = plt.subplots(figsize=(8.8, 4.8))
    x_pos = np.arange(len(income_order))
    bars = ax1.bar(
        x_pos - 0.18,
        income_summary["default_rate"],
        width=0.35,
        color="#D9534F",
        label="Default Rate (%)",
    )
    ax1.set_ylabel("Default Rate (%)", color="#D9534F")
    ax1.tick_params(axis="y", labelcolor="#D9534F")
    ax1.set_ylim(0, income_summary["default_rate"].max() * 1.25)

    ax2 = ax1.twinx()
    bars2 = ax2.bar(
        x_pos + 0.18,
        income_summary["avg_loan_amnt"],
        width=0.35,
        color="#2E86AB",
        label="Avg Loan Amount ($)",
    )
    ax2.set_ylabel("Average Loan Amount ($)", color="#2E86AB")
    ax2.tick_params(axis="y", labelcolor="#2E86AB")
    ax2.set_ylim(0, income_summary["avg_loan_amnt"].max() * 1.25)
    ax2.grid(False)

    for b in bars:
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{b.get_height():.1f}%", ha="center", fontsize=8.5, color="#900C3F", fontweight="bold")
    for b in bars2:
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 250, f"${b.get_height():,.0f}", ha="center", fontsize=8.5, color="#1B4F72", fontweight="bold")

    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(income_order)
    ax1.set_title("Income-Wise Loan Analysis: Default Rate vs. Average Loan Amount")
    plt.tight_layout()
    plt.savefig(charts_dir / "05_income_wise_loan_analysis.png")
    plt.close(fig)


def compute_metrics(df: pd.DataFrame, audit: dict) -> dict:
    """Compute portfolio KPIs and category breakdowns for validation."""
    total_apps = int(len(df))
    total_amount = int(df["loan_amnt"].sum())
    defaulted_loans = int(df["loan_status"].sum())
    non_defaulted_loans = total_apps - defaulted_loans
    default_rate = round((defaulted_loans / total_apps) * 100, 2)
    avg_loan_amount = round(float(df["loan_amnt"].mean()), 2)
    median_loan_amount = round(float(df["loan_amnt"].median()), 2)

    by_grade = (
        df.groupby("loan_grade")
        .agg(
            total_loans=("loan_id", "count"),
            defaulted_loans=("loan_status", "sum"),
            total_loan_amount=("loan_amnt", "sum"),
            avg_loan_amount=("loan_amnt", "mean"),
            avg_interest_rate=("loan_int_rate", "mean"),
        )
        .assign(
            default_rate_pct=lambda x: (x["defaulted_loans"] / x["total_loans"] * 100).round(2),
            avg_loan_amount=lambda x: x["avg_loan_amount"].round(2),
            avg_interest_rate=lambda x: x["avg_interest_rate"].round(2),
        )
        .sort_index()
        .reset_index()
        .to_dict(orient="records")
    )

    by_purpose = (
        df.groupby("loan_intent")
        .agg(
            total_loans=("loan_id", "count"),
            defaulted_loans=("loan_status", "sum"),
            total_loan_amount=("loan_amnt", "sum"),
            avg_loan_amount=("loan_amnt", "mean"),
        )
        .assign(
            default_rate_pct=lambda x: (x["defaulted_loans"] / x["total_loans"] * 100).round(2),
            avg_loan_amount=lambda x: x["avg_loan_amount"].round(2),
        )
        .sort_values("default_rate_pct", ascending=False)
        .reset_index()
        .to_dict(orient="records")
    )

    income_order = [
        "Low (<35K)",
        "Lower-Middle (35K-55K)",
        "Upper-Middle (55K-85K)",
        "High (85K+)",
    ]
    by_income = (
        df.groupby("income_group")
        .agg(
            total_loans=("loan_id", "count"),
            defaulted_loans=("loan_status", "sum"),
            total_loan_amount=("loan_amnt", "sum"),
            avg_loan_amount=("loan_amnt", "mean"),
        )
        .assign(
            default_rate_pct=lambda x: (x["defaulted_loans"] / x["total_loans"] * 100).round(2),
            avg_loan_amount=lambda x: x["avg_loan_amount"].round(2),
        )
        .reindex(income_order)
        .reset_index()
        .to_dict(orient="records")
    )

    by_home = (
        df.groupby("person_home_ownership")
        .agg(
            total_loans=("loan_id", "count"),
            defaulted_loans=("loan_status", "sum"),
        )
        .assign(default_rate_pct=lambda x: (x["defaulted_loans"] / x["total_loans"] * 100).round(2))
        .sort_values("default_rate_pct", ascending=False)
        .reset_index()
        .to_dict(orient="records")
    )

    return {
        "audit": audit,
        "kpis": {
            "total_loan_applications": total_apps,
            "total_loan_amount": total_amount,
            "defaulted_loans": defaulted_loans,
            "non_defaulted_loans": non_defaulted_loans,
            "default_rate_pct": default_rate,
            "average_loan_amount": avg_loan_amount,
            "median_loan_amount": median_loan_amount,
            "average_interest_rate_pct": round(float(df["loan_int_rate"].mean()), 2),
            "average_borrower_income": round(float(df["person_income"].mean()), 2),
        },
        "by_grade": by_grade,
        "by_purpose": by_purpose,
        "by_income_group": by_income,
        "by_home_ownership": by_home,
    }


def main() -> None:
    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)

    df_cleaned, audit = clean_dataset(RAW_DATA_PATH)
    df_cleaned.to_csv(PROCESSED_DATA_PATH, index=False)

    generate_charts(df_cleaned, CHARTS_DIR)
    metrics = compute_metrics(df_cleaned, audit)

    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print("Cleaning & EDA completed successfully.")
    print(f"Raw rows: {audit['raw_row_count']:,} -> Cleaned rows: {audit['cleaned_row_count']:,}")
    print(f"Total Loan Amount: ${metrics['kpis']['total_loan_amount']:,}")
    print(f"Defaulted Loans: {metrics['kpis']['defaulted_loans']:,} ({metrics['kpis']['default_rate_pct']}%)")
    print(f"Cleaned CSV saved to: {PROCESSED_DATA_PATH}")


if __name__ == "__main__":
    main()
