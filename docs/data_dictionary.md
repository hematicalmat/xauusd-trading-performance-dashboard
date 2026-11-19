# Data Dictionary — FX Replay Backtesting Schema

## 1. Overview
This document defines the schema, data types, physical units, field mappings, missing value distributions, and derived feature engineering specifications for the FX Replay export dataset used in the **XAUUSD Quantitative Trading Research & Risk Management System**.

- **Primary Source File:** `data/raw/backtesting-analytics (2).csv` *(git-ignored for proprietary confidentiality)*
- **Instrument:** Spot Gold vs. US Dollar (`XAUUSD`)
- **Sample Count:** 171 closed trade executions
- **Inception Account Capital:** $10,000.00 USD

---

## 2. Raw Dataset Schema (22 Original Columns)

The table below outlines all 22 columns as exported by FX Replay and parsed by `load_trade_data()` in `src/analytics/performance.py`:

| Column Name | Ingestion Type | Storage Type | Physical Units | Missing % | Institutional Definition & Usage |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `id` | `int64` | `int64` | Discrete Integer | 0.00% | Unique trade execution identifier. Verified 100% unique across all 171 records with zero duplicates. |
| `dateStart` | `string` | `datetime64[ns]` | UTC Timestamp | 0.00% | Exact timestamp of position entry order execution (`YYYY/MM/DD HH:MM:SS`). Sorted chronologically upon ingestion. |
| `dateEnd` | `string` | `datetime64[ns]` | UTC Timestamp | 0.00% | Exact timestamp of position closing order execution (`YYYY/MM/DD HH:MM:SS`). Used to calculate holding duration. |
| `pair` | `string` | `string` | Financial Ticker | 0.00% | Traded financial instrument. 100% of rows are `XAUUSD` (Spot Gold vs US Dollar). |
| `uPnL` | `float64` | `float64` | USD ($) | 0.00% | Unrealized Profit & Loss. Snapshot of floating, open paper gain/loss during backtest playback. 158 of 171 rows are `0.0`. Excluded from closed-trade performance metrics. |
| `rPnL` | `float64` | `float64` | USD ($) | 0.00% | Realized Profit & Loss. Settled net monetary gain/loss credited or debited to cash equity upon exit. Used as the core performance metric. |
| `side` | `string` | `category` | Directional String | 0.00% | Direction of the trade: `buy` (Long) or `sell` (Short). Sample contains 123 BUY trades (71.93%) and 48 SELL trades (28.07%). |
| `entryPrice` | `float64` | `float64` | USD / Troy Ounce | 0.00% | Volume-weighted average entry execution fill price for gold in USD. |
| `initialSL` | `float64` | `float64` | USD / Troy Ounce | 0.00% | Initial stop-loss price level set at order inception. Used to compute planned dollar risk and R-multiples. |
| `maxTP` | `float64` | `float64` | USD / Troy Ounce | 81.29% | Maximum take-profit target price level if set in platform. Null (missing) in 139 trades where exit was managed dynamically or trailed. |
| `idealTP` | `float64` | `float64` | USD / Troy Ounce | 0.00% | Theoretical target price level recorded in strategy order setup. |
| `amount` | `int64` | `int64` | Troy Ounces (Units) | 0.00% | Position volume in base units (troy ounces of gold). In XAUUSD spot pricing, a \$1.00 move equals \$1.00 P&L per ounce. |
| `amountClosed` | `int64` | `int64` | Troy Ounces (Units) | 0.00% | Position volume closed at exit. In this dataset, all trades exited 100% of position (`amountClosed == amount`). |
| `status` | `string` | `category` | Trade State | 0.00% | Lifecycle status of the trade (`closed` vs `open`). 100% of trades in this dataset are `closed`. |
| `day` | `int64` | `int64` | Integer (1–7) | 0.00% | Numerical day of the week corresponding to trade entry execution (1 = Monday, 5 = Friday). |
| `tags` | `float64` | `object` | Nullable string | 100.00% | User-defined strategy tags or notes. 100% missing (empty) in this export; disregarded in calculations. |
| `avgClosePrice` | `float64` | `float64` | USD / Troy Ounce | 0.00% | Volume-weighted average exit fill price across all closing executions. |
| `avgRiskReward` | `float64` | `float64` | R-Multiple Ratio | 0.00% | Realized Risk-to-Reward ratio recorded by platform tracking. Negative for stop-outs (~-1.0R), positive for winning expansions. |
| `maxRiskReward` | `float64` | `float64` | R-Multiple Ratio | 0.00% | Maximum favorable excursion (MFE) expressed in R-multiples attained during trade life. |
| `exchangeRate` | `int64` | `float64` | Conversion Rate | 0.00% | Multiplier converting quote currency to account balance currency. Equals `1.0` because XAUUSD quote is USD and account is USD. |
| `initialBalance` | `int64` | `float64` | USD ($) | 0.00% | Baseline account cash capital at backtest inception (\$10,000.00 USD). |
| `currentRealizedBalance` | `float64` | `float64` | USD ($) | 0.00% | Cumulative realized cash balance immediately following the trade exit. Reconciled against cumulative `rPnL`. |

---

## 3. Trading Friction & Commission Accounting Notice

In the FX Replay backtesting engine:
- **Broker Commissions & Exchange Fees:** Explicit `fee` or `commissions` columns are not broken out into separate fields. Instead, execution costs, spread markups, and slippage assumptions are embedded directly into the executed fill prices (`entryPrice` and `avgClosePrice`).
- **Realized P&L Settling:** The reported `rPnL` directly reflects the net cash credit or debit after factoring in spread and fill pricing.
- **Cash Conservation Validation:** The data ingestion pipeline asserts the accounting identity $\text{initialBalance} + \sum \text{rPnL} = \text{currentRealizedBalance}$, which holds to $7.28 \times 10^{-12}$ USD, confirming zero unaccounted cash leakages.

---

## 4. Derived & Engineered Research Variables

The following variables are computed programmatically by `PerformanceAnalyzer`, `StrategyAnalyzer`, and `RiskEngine` during ingestion:

| Variable Name | Mathematical Formula | Physical Units | Source Code Module | Description |
| :--- | :--- | :--- | :--- | :--- |
| `duration_seconds` | `(dateEnd - dateStart).total_seconds()` | Seconds | `src/analytics/performance.py` | Total time elapsed between position entry fill and closing fill. Checked with assertion `duration_seconds >= 0`. |
| `holding_hours` | `duration_seconds / 3600.0` | Hours | `src/analytics/strategy_analysis.py` | Holding duration converted to decimal hours for duration bucketing. |
| `sl_distance` | `abs(entryPrice - initialSL)` | USD / pt | `src/risk/risk_engine.py` | Distance in gold price points between entry fill and initial protective stop. |
| `planned_risk_usd` | `sl_distance * amount * contract_size` | USD ($) | `src/risk/risk_engine.py` | Theoretical monetary loss if position hit stop loss without slippage. |
| `risk_pct_balance` | `(planned_risk_usd / prior_equity) * 100` | % | `src/risk/risk_engine.py` | Planned dollar risk expressed as a percentage of account equity at trade inception. |
| `R_multiple` | `rPnL / planned_risk_usd` | Dimensionless (R) | `src/simulation/monte_carlo.py` | Empirical realized return normalized by initial planned monetary risk. |
| `peak_equity` | `cummax(equity)` | USD ($) | `src/analytics/performance.py` | Highest cumulative realized account equity attained up to the current trade step. |
| `drawdown_dollars` | `peak_equity - equity` | USD ($) | `src/analytics/performance.py` | Dollar decline from the historical high-water mark. |
| `drawdown_pct` | `(drawdown_dollars / peak_equity) * 100` | % | `src/analytics/performance.py` | Percentage decline relative to the historical high-water mark. |

---

## 5. Ingestion Validation Rules & Integrity Checks

The `load_trade_data()` function enforces four mandatory data quality gates before any analytical calculation begins:

1. **Deduplication:** Verifies that no two rows share the same `id`. Duplicates are detected and flagged.
2. **Lifecycle Status Filtering:** Excludes non-closed positions (`status != 'closed'`) so floating paper P&L does not contaminate closed-trade metrics.
3. **Chronological Ordering:** Sorts records sequentially by `dateStart`, `dateEnd`, and `id`.
4. **Duration Non-Negativity:** Asserts `(dateEnd - dateStart) >= 0`. Any negative duration raises an immediate `ValueError`.
