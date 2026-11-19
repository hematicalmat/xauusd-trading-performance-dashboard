"""
Data Inspection Script for Quantitative Trading Research & Risk Management System
File: src/inspect_data.py
Target File: data/raw/backtesting-analytics (2).csv
Report Output: reports/data_inspection.txt
"""

import sys
from pathlib import Path
import pandas as pd


def inspect_dataset():
    # Define file paths relative to project root
    base_dir = Path(__file__).resolve().parent.parent
    csv_path = base_dir / "data" / "raw" / "backtesting-analytics (2).csv"
    report_dir = base_dir / "reports"
    report_path = report_dir / "data_inspection.txt"

    # Ensure reports directory exists
    report_dir.mkdir(parents=True, exist_ok=True)

    # Buffer for collecting report output
    lines = []

    def log(msg=""):
        print(msg)
        lines.append(str(msg))

    log("=" * 80)
    log("QUANTITATIVE TRADING RESEARCH & RISK MANAGEMENT SYSTEM")
    log("STAGE 1: RAW DATA INSPECTION REPORT")
    log("=" * 80)
    log(f"Target File: {csv_path.name}")
    log(f"Full Path:   {csv_path}")
    log()

    # 1. Read CSV using Pandas
    if not csv_path.exists():
        raise FileNotFoundError(f"Source file not found at: {csv_path}")

    # Set Pandas display options so output is never truncated
    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_rows", None)
    pd.set_option("display.width", 1000)

    df = pd.read_csv(csv_path)
    log("[Requirement 1] Successfully loaded CSV into Pandas DataFrame.")
    log()

    # 2. Display all column names without truncation
    log("-" * 80)
    log(f"[Requirement 2] Column Names ({len(df.columns)} total columns):")
    log("-" * 80)
    for idx, col in enumerate(df.columns, 1):
        log(f"  {idx:2d}. {col}")
    log()

    # 3. Display the first 10 rows
    log("-" * 80)
    log("[Requirement 3] First 10 Rows:")
    log("-" * 80)
    log(df.head(10).to_string())
    log()

    # 4. Display total number of records
    log("-" * 80)
    log("[Requirement 4] Total Number of Records:")
    log("-" * 80)
    log(f"  Total Rows (Records): {len(df)}")
    log(f"  Total Columns:        {len(df.columns)}")
    log(f"  DataFrame Shape:      {df.shape}")
    log()

    # 5. Identify data types
    log("-" * 80)
    log("[Requirement 5] Data Types per Column:")
    log("-" * 80)
    dtype_df = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values
    })
    log(dtype_df.to_string(index=False))
    log()

    # 6. Count missing values per column
    log("-" * 80)
    log("[Requirement 6] Missing Values per Column:")
    log("-" * 80)
    missing_count = df.isna().sum()
    missing_pct = (df.isna().mean() * 100).round(2)
    missing_df = pd.DataFrame({
        "Column": df.columns,
        "Missing Count": missing_count.values,
        "Missing Percentage (%)": missing_pct.values
    })
    log(missing_df.to_string(index=False))
    log()

    # 7. Detect duplicate trade IDs
    log("-" * 80)
    log("[Requirement 7] Duplicate Trade IDs:")
    log("-" * 80)
    if "id" in df.columns:
        dup_count = df["id"].duplicated().sum()
        total_unique_ids = df["id"].nunique()
        log(f"  Total Unique IDs:     {total_unique_ids}")
        log(f"  Duplicate ID Count:   {dup_count}")
        if dup_count > 0:
            dup_ids = df[df["id"].duplicated(keep=False)]["id"].tolist()
            log(f"  Duplicate IDs found: {dup_ids}")
        else:
            log("  Result: No duplicate trade IDs found. Every ID is unique.")
    else:
        log("  Warning: 'id' column not present in DataFrame.")
    log()

    # 8. Identify unique trading pairs
    log("-" * 80)
    log("[Requirement 8] Unique Trading Pairs:")
    log("-" * 80)
    if "pair" in df.columns:
        unique_pairs = df["pair"].unique().tolist()
        pair_counts = df["pair"].value_counts().to_dict()
        log(f"  Unique Trading Pairs Count: {len(unique_pairs)}")
        log(f"  Trading Pairs:              {unique_pairs}")
        log("  Distribution:")
        for pair, count in pair_counts.items():
            log(f"    - {pair}: {count} trades ({count / len(df) * 100:.2f}%)")
    else:
        log("  Warning: 'pair' column not present in DataFrame.")
    log()

    # 9. Identify unique trade statuses and buy/sell distribution
    log("-" * 80)
    log("[Requirement 9] Unique Trade Statuses and Buy/Sell Distribution:")
    log("-" * 80)
    if "status" in df.columns:
        unique_statuses = df["status"].unique().tolist()
        status_counts = df["status"].value_counts(dropna=False).to_dict()
        log(f"  Unique Statuses: {unique_statuses}")
        log("  Status Distribution:")
        for status, count in status_counts.items():
            log(f"    - {status}: {count} ({count / len(df) * 100:.2f}%)")
    else:
        log("  Warning: 'status' column not present in DataFrame.")

    log()
    if "side" in df.columns:
        side_counts = df["side"].value_counts(dropna=False).to_dict()
        unique_sides = df["side"].unique().tolist()
        log(f"  Unique Trade Sides: {unique_sides}")
        log("  Buy/Sell Distribution:")
        for side, count in side_counts.items():
            log(f"    - {side}: {count} ({count / len(df) * 100:.2f}%)")
    else:
        log("  Warning: 'side' column not present in DataFrame.")
    log()

    # 10. Display earliest and latest trade dates
    log("-" * 80)
    log("[Requirement 10] Earliest and Latest Trade Dates:")
    log("-" * 80)
    for col in ["dateStart", "dateEnd"]:
        if col in df.columns:
            dt_series = pd.to_datetime(df[col], errors="coerce")
            earliest = dt_series.min()
            latest = dt_series.max()
            log(f"  Column: '{col}'")
            log(f"    Earliest Date: {earliest}")
            log(f"    Latest Date:   {latest}")
        else:
            log(f"  Column '{col}' not found.")
    log()

    # 11. Calculate basic descriptive statistics for uPnL and rPnL
    log("-" * 80)
    log("[Requirement 11] Descriptive Statistics for uPnL and rPnL:")
    log("-" * 80)
    pnl_cols = [c for c in ["uPnL", "rPnL"] if c in df.columns]
    if pnl_cols:
        desc = df[pnl_cols].describe()
        log(desc.to_string())
        log()
        log("  Additional Metrics:")
        for col in pnl_cols:
            log(f"  - {col}:")
            log(f"      Sum:     {df[col].sum():.4f}")
            log(f"      Median:  {df[col].median():.4f}")
            log(f"      Std Dev: {df[col].std():.4f}")
            log(f"      Min:     {df[col].min():.4f}")
            log(f"      Max:     {df[col].max():.4f}")
    else:
        log("  Warning: Neither 'uPnL' nor 'rPnL' found in DataFrame.")
    log()

    log("=" * 80)
    log("END OF INSPECTION REPORT")
    log("=" * 80)

    # Save to reports/data_inspection.txt
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"\n[OK] Inspection report successfully saved to: {report_path}")


if __name__ == "__main__":
    inspect_dataset()

