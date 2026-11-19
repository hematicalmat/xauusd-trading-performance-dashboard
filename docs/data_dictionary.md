# Data Dictionary — FX Replay Backtesting Schema

## Overview
This document defines the schema, data types, physical units, source mappings, and descriptions for all 22 columns in the FX Replay export dataset (`data/raw/backtesting-analytics (2).csv`).

---

## Schema Reference

| Column Name | Data Type | Physical Units | Missing % | Description |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `int64` | Discrete Integer | 0.00% | Unique identifier for each trade execution. All 171 values are unique. |
| `dateStart` | `string` (`YYYY/MM/DD HH:MM:SS`) | UTC Timestamp | 0.00% | Exact timestamp of position entry order execution. |
| `dateEnd` | `string` (`YYYY/MM/DD HH:MM:SS`) | UTC Timestamp | 0.00% | Exact timestamp of position closing order execution. |
| `pair` | `string` | Financial Symbol | 0.00% | Traded financial instrument. In this dataset, 100% of rows are `XAUUSD` (Spot Gold vs US Dollar). |
| `uPnL` | `float64` | USD ($) | 0.00% | Unrealized Profit & Loss. Snapshot of open floating gain/loss during backtest playback. 158 of 171 rows are `0.0`. |
| `rPnL` | `float64` | USD ($) | 0.00% | Realized Profit & Loss. Actual settled cash gain/loss credited/debited upon position exit. Matches broker balance changes. |
| `side` | `string` | Category (`buy` / `sell`) | 0.00% | Direction of the trade. 123 BUY (Long) trades (71.9%) and 48 SELL (Short) trades (28.1%). |
| `entryPrice` | `float64` | USD per Ounce | 0.00% | Executed entry fill price for gold in USD. |
| `initialSL` | `float64` | USD per Ounce | 0.00% | Initial stop loss price level placed at trade inception. |
| `maxTP` | `float64` | USD per Ounce | 81.29% | Maximum take profit order level recorded if specified. Null in 139 trades where take profit was discretionary or trailed. |
| `idealTP` | `float64` | USD per Ounce | 0.00% | Theoretical target price level modeled in strategy setup. |
| `amount` | `int64` | Troy Ounces (Units) | 0.00% | Position volume in base asset units (troy ounces of gold). A \$1.00 move equals \$1.00 P&L per unit. |
| `amountClosed` | `int64` | Troy Ounces (Units) | 0.00% | Position volume closed at exit. In this dataset, all trades closed 100% of position (`amountClosed == amount`). |
| `status` | `string` | Category (`closed` / `open`) | 0.00% | Lifecycle status of the trade. 100% of trades in this dataset are `closed`. |
| `day` | `int64` | Day of Week (1-7) | 0.00% | Numerical day of week corresponding to trade execution. |
| `tags` | `float64` | Nullable string | 100.00% | User-defined strategy tags or notes. 100% missing (empty) in this export. |
| `avgClosePrice` | `float64` | USD per Ounce | 0.00% | Volume-weighted average exit fill price across all closing fills. |
| `avgRiskReward` | `float64` | R-Multiple Ratio | 0.00% | Realized Risk-to-Reward ratio recorded by platform tracking. Negative for losses (-1.0R), positive for wins. |
| `maxRiskReward` | `float64` | R-Multiple Ratio | 0.00% | Maximum favorable excursion in R-multiples achieved during trade life. |
| `exchangeRate` | `int64` | Currency Multiplier | 0.00% | Quote currency exchange rate to account currency. Equal to `1` (since quote is USD and balance is USD). |
| `initialBalance` | `int64` | USD ($) | 0.00% | Starting account cash balance at backtest inception (\$10,000 USD). |
| `currentRealizedBalance` | `float64` | USD ($) | 0.00% | Cumulative realized account cash equity immediately following trade exit. |

---

## Derived Research Variables

| Variable Name | Calculation Formula | Units | Description |
| :--- | :--- | :--- | :--- |
| `sl_distance` | `abs(entryPrice - initialSL)` | USD / pt | Stop loss distance in points. |
| `planned_risk_usd` | `sl_distance * amount * contract_size` | USD ($) | Planned monetary loss if stop loss is triggered. |
| `duration_seconds` | `(dateEnd - dateStart).total_seconds()` | Seconds | Trade holding time between execution and exit. |
| `R_multiple` | `rPnL / planned_risk_usd` | Dimensionless (R) | Realized return normalized by planned risk. |
| `drawdown_dollars` | `cummax(equity) - equity` | USD ($) | Peak-to-trough decline in account capital. |
| `drawdown_pct` | `(drawdown_dollars / peak_equity) * 100` | % | Drawdown expressed as percentage of peak equity. |

