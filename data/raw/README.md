# Proprietary Trade Data Directory

This directory is designated for raw backtest execution logs exported from backtesting platforms (such as FX Replay).

## Data Privacy & Confidentiality Notice
To protect proprietary trading strategies and non-public execution data, raw CSV, Excel, and Parquet data files placed in this directory are **strictly ignored by version control (`.gitignore`)** and will not be tracked or published to public repositories.

### Expected File Specifications (Local Execution)
For local research and dashboard execution:
- **Default Filename:** `backtesting-analytics (2).csv`
- **Instrument:** XAUUSD (Spot Gold)
- **Required Columns:** `id`, `side`, `dateStart`, `dateEnd`, `entryPrice`, `avgClosePrice`, `amount`, `rPnL`, `uPnL`, `fee`, `commissions`

Refer to [data_dictionary.md](../../docs/data_dictionary.md) for full column definitions and data types.

