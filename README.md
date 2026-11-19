# XAUUSD Quantitative Trading Performance Dashboard

[![Python](https://img.shields.io/badge/Python-3.13+-blue.svg)](https://www.python.org/)
[![Pytest](https://img.shields.io/badge/Tests-42%20Passed-brightgreen.svg)](https://pytest.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit%201.51-red.svg)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Visuals-Plotly%206.3-orange.svg)](https://plotly.com/)
[![Asset](https://img.shields.io/badge/Asset-XAUUSD%20Spot%20Gold-gold.svg)]()
[![Theme](https://img.shields.io/badge/Design-Midnight%20Black%20%26%20Gold-090B10.svg)]()

A production-grade, minimalist quantitative financial analytics platform and institutional research dashboard developed in Python. Engineered to audit, analyze, and visualize systematic trading performance on Spot Gold (**XAUUSD**), demonstrating institutional-grade quantitative finance knowledge, rigorous accounting integrity, and clean software architecture.

---

## Table of Contents
- [Executive Overview](#executive-overview)
- [Key Performance Highlights](#key-performance-highlights)
- [Strategy Edge & Asymmetric Mechanics](#strategy-edge--asymmetric-mechanics)
- [Interactive 4-Page Dashboard Modules](#interactive-4-page-dashboard-modules)
- [Dashboard Visual Previews & Screenshots](#dashboard-visual-previews--screenshots)
- [System Architecture & Folder Structure](#system-architecture--folder-structure)
- [Technologies & Tools Used](#technologies--tools-used)
- [Data Requirements & Ingestion Standards](#data-requirements--ingestion-standards)
- [Installation & Quickstart Guide](#installation--quickstart-guide)
- [Automated Testing & Accounting Verification](#automated-testing--accounting-verification)
- [Limitations & Institutional Disclaimer](#limitations--institutional-disclaimer)
- [Author & Contact](#author--contact)

---

## Executive Overview

Systematic strategies with sub-20% win rates are frequently misunderstood by retail market participants, yet they form the cornerstone of institutional trend-following hedge funds and managed futures portfolios. This platform provides an end-to-end quantitative performance audit evaluated against **171 verified closed trade executions** in Spot Gold (**XAUUSD**) from the FX Replay backtesting engine.

### Core Objectives:
1. **Mathematical Accounting Rigor:** Vectorized calculation of closed-trade performance metrics reconciling machine epsilon discrepancies ($7.28 \times 10^{-12}$) between cumulative trade-level P&L and terminal balance progression.
2. **Asymmetric Payoff Analysis:** In-depth modeling of how an **18.71% win rate** produces a **+191.67% net return** on capital via disciplined stop truncation and high-volatility trend expansion.
3. **Robust Risk Management:** Rigorous evaluation of peak-to-trough drawdown (**4.45%** or **$971.42**), recovery factor (**19.73**), and equity survival across 35 consecutive losses.
4. **Institutional Trading Terminal UX:** Clean, responsive web dashboard built with Streamlit and Plotly implementing a **Midnight Black & Gold** trading terminal aesthetic (deep black `#090B10`, charcoal panels `#171C25`, premium gold `#D9B65D`, teal `#2DD4BF`, soft red `#F87171`).

---

## Key Performance Highlights

All performance statistics are derived directly from empirical, verified execution records without synthetic inflation or curve-fitting:

| Performance Indicator | Strategy Value | Benchmark / Institutional Context |
| :--- | :--- | :--- |
| **Inception Account Capital** | **$10,000.00** | Initial balance baseline at backtest start |
| **Terminal Realized Capital** | **$29,167.28** | Realized equity after 171 closed executions |
| **Total Net Realized Profit** | **+$19,167.28** | Net settled capital gain (**+191.67% Return**) |
| **Total Completed Trades** | **171** | Zero duplicate IDs; 100% closed trades audited |
| **Winning Trades (Wins)** | **32 (18.71%)** | 18.93% excluding 2 breakeven trades |
| **Losing Trades (Losses)** | **137 (80.12%)** | Strictly controlled stop-loss executions |
| **Breakeven Trades** | **2 (1.17%)** | Exact $0.00 P&L exits |
| **Profit Factor** | **6.5605** | Gross Profit ($22,614.47) / Gross Loss ($3,447.19) |
| **Payoff Ratio (Avg Win / \|Avg Loss\|)** | **28.09 : 1** | Average win of **$706.70** vs average loss of **$25.16** |
| **Expectancy Per Trade** | **+$112.09** | Positive expected value across all executed trades |
| **Average Risk-to-Reward (Wins)** | **3.23 R** | 1.72 R across all 171 trades |
| **Maximum Drawdown ($)** | **$971.42** | Maximum dollar peak-to-trough decline |
| **Maximum Drawdown (%)** | **4.45%** | Preserved capital through 35 consecutive losses |
| **Recovery Factor** | **19.73** | Net Profit / Maximum Dollar Drawdown |
| **Accounting Discrepancy** | **$7.28 \times 10^{-12}$** | Exact machine epsilon capital reconciliation |

---

## Strategy Edge & Asymmetric Mechanics

### The Mathematics of Sub-20% Win Rate Profitability
The mathematical edge of the strategy is rooted in **positive payoff asymmetry**:
$$\text{Breakeven Win Rate} = \frac{1}{1 + \text{Payoff Ratio}} = \frac{1}{1 + 28.09} \approx 3.44\%$$

Because the strategy requires only a **3.44% win rate** to break even, an achieved win rate of **18.71%** delivers an extraordinary statistical edge:
1. **Aggressive Stop Truncation:** Across 137 losing trades, the average loss was rigidly held to **-$25.16**, preventing single-trade catastrophic drawdown.
2. **Uncapped Trend Expansion:** 32 winning breakout trades reached an average gain of **+$706.70**, meaning a single winning trade pays for over 28 consecutive full-sized losses.
3. **Directional Conviction (Short Alpha):** Short (SELL) executions demonstrated remarkable efficacy:
   - **SELL (Short):** 48 trades, **25.00% Win Rate**, **10.71 Profit Factor**, **+$177.07 Expectancy/Trade**
   - **BUY (Long):** 123 trades, **16.26% Win Rate**, **5.15 Profit Factor**, **+$86.73 Expectancy/Trade**

---

## Interactive 4-Page Dashboard Modules

The user interface in `dashboard/app.py` is structured into four dedicated institutional pages:

1. **Overview Page**
   - **Research Context Banner:** Formal audit framework detailing sample size, inception capital, and strategy characteristics.
   - **KPI Cards:** Net Profit (`+$19,167.28` in gold), Total Trades (`171`), Win Rate (`18.71%`), and Profit Factor (`6.56`).
   - **Interactive Equity Curve:** Plotly chart featuring a glowing champagne gold line (`#D9B65D`), subtle gold gradient fill, and high-water mark tracking.
   - **Strategic Takeaways:** Structured summary highlighting drawdown containment through consecutive losses.

2. **Performance Page**
   - **Profit/Loss Cards:** Gross Profit (`+$22,614.47` in teal), Gross Loss (`-$3,447.19` in soft red), Expectancy (`+$112.09`), and Max Drawdown (`4.45%`).
   - **Outcome Distribution Donut Chart:** Three-color breakdown with teal (`#2DD4BF`) for Wins, soft red (`#F87171`) for Losses, and muted slate (`#64748B`) for Breakeven.
   - **Color-Separated P&L Histogram:** Frequency distribution separating positive returns (teal) from stop-outs (soft red) with a dashed gold zero baseline.
   - **Comprehensive Audit Table:** Tabular breakdown of capital expansion, recovery factor, and holding duration moments.

3. **Trade History Page**
   - **Financial Terminal Table:** High-contrast execution table featuring directional badges (`🟢 BUY` vs `🔴 SELL`), entry/exit fill prices, position sizes, and color-coded realized P&L values.
   - **Summary Counter Badges:** Live dynamic display of total filtered trades, Long/Short breakdown, and net filtered P&L.
   - **Dynamic Filtering Controls:** Direction filter (All, BUY, SELL), outcome filter (All, Winners, Losers, Breakeven), and instant text search across Trade ID and Price levels.
   - **Export Capability:** One-click CSV download of active filtered trade subsets.

4. **Strategy Diagnostics Page**
   - **Core Metrics:** Average Win (`+$706.70`), Average Loss (`-$25.16`), Payoff Ratio (`28.09 : 1`), and Average R:R (`3.23 R`).
   - **Directional Breakdown Table:** Side-by-side comparative table analyzing Longs vs Shorts across 8 institutional metrics.
   - **Efficiency Comparison Chart:** Side-by-side grouped bars comparing Profit Factor, Win Rate, and Expectancy between Longs (teal) and Shorts (soft red).
   - **Quantitative Thesis:** Detailed mathematical commentary on loss truncation and short-side alpha.

---

## Dashboard Visual Previews & Screenshots

The four views of the dashboard are designed according to institutional trading terminal standards (Midnight Black & Gold theme). Once screenshot assets are captured from the running application, place them into `docs/screenshots/` using the designated filenames:

| View Name | Asset File Path | Visual Elements Displayed |
| :--- | :--- | :--- |
| **1. Overview** | `docs/screenshots/overview.png` | Research context banner, 4 KPI cards, interactive gold equity curve with high-water mark, strategic summary. |
| **2. Performance** | `docs/screenshots/performance.png` | Gross profit/loss cards, outcome distribution donut chart, color-separated P&L histogram, comprehensive audit table. |
| **3. Trade History** | `docs/screenshots/trade_history.png` | Search/filter toolbar, dynamic execution summary badges, terminal-styled trade table with direction markers. |
| **4. Strategy** | `docs/screenshots/strategy.png` | Win/loss averages, payoff ratio, Long vs Short comparative breakdown table, and grouped efficiency bar chart. |

> [!NOTE]
> **Asset Rendering Notice:** To view image previews in your GitHub repository, capture the 4 dashboard views at full resolution (1600 × 900+ px) and save them to `docs/screenshots/overview.png`, `docs/screenshots/performance.png`, `docs/screenshots/trade_history.png`, and `docs/screenshots/strategy.png`. Refer to [docs/screenshots/README.md](docs/screenshots/README.md) for capture instructions.

<!--
![Overview Dashboard](docs/screenshots/overview.png)
![Performance Dashboard](docs/screenshots/performance.png)
![Trade History Dashboard](docs/screenshots/trade_history.png)
![Strategy Dashboard](docs/screenshots/strategy.png)
-->

---

## System Architecture & Folder Structure

```text
project-trading/
├── .gitignore                         # Comprehensive git security rules (protects private data)
├── README.md                          # Institutional project documentation & overview
├── requirements.txt                   # Production package dependencies
├── dashboard/
│   └── app.py                         # 4-page Streamlit & Plotly institutional dashboard
├── data/
│   └── raw/
│       ├── .gitkeep                   # Preserves folder in version control
│       ├── README.md                  # Confidentiality & local data placement instructions
│       └── backtesting-analytics (2).csv  # [EXCLUDED] Proprietary trade execution log
├── docs/
│   ├── data_dictionary.md             # 22-column schema definitions & units
│   ├── methodology.md                 # Mathematical proofs & accounting derivations
│   └── screenshots/
│       └── README.md                  # Screenshot specifications & capture instructions
├── reports/
│   ├── data_inspection.txt            # Stage 1 data audit report
│   ├── performance_report.txt         # Stage 2 quantitative performance audit
│   ├── risk_management_report.txt     # Stage 3 risk & sizing analysis
│   ├── monte_carlo_report.txt         # Stage 4 Monte Carlo bootstrap report
│   ├── monte_carlo_balance_distribution.png
│   ├── monte_carlo_equity_paths.png
│   └── research_report.pdf            # 5-page publication-grade PDF research paper
├── src/
│   ├── inspect_data.py                # Standalone data inspection script
│   ├── generate_pdf_report.py         # Automated ReportLab PDF generator
│   ├── analytics/
│   │   ├── __init__.py                # Analytics package exports
│   │   ├── performance.py             # Vectorized performance analytics engine
│   │   └── strategy_analysis.py       # Directional & duration analysis engine
│   ├── regime/
│   │   ├── __init__.py
│   │   └── regime_classifier.py       # ADX/EMA/ATR market regime classifier
│   ├── risk/
│   │   ├── __init__.py
│   │   └── risk_engine.py             # Position sizing & risk simulation engine
│   └── simulation/
│       ├── __init__.py
│       └── monte_carlo.py             # 10,000-path bootstrap resampling engine
└── tests/
    ├── test_performance.py            # Performance calculation unit tests (6 tests)
    ├── test_strategy_analysis.py      # Strategy analysis unit tests (7 tests)
    ├── test_risk_engine.py            # Risk engine & position sizing tests (10 tests)
    ├── test_monte_carlo.py            # Monte Carlo simulation tests (10 tests)
    └── test_regime.py                 # Market regime & look-ahead tests (9 tests)
```

---

## Technologies & Tools Used

- **Programming Language:** Python 3.13+
- **Data Engineering:** `pandas` (vectorized data transformations, chronological sorting, datetime indexing), `numpy` (high-performance numerical array operations)
- **Scientific Computing & Statistics:** `scipy` (distribution percentiles, moment calculations, bootstrapping)
- **Interactive Web Frontend:** `streamlit` 1.51+ (reactive UI, session state management, caching)
- **Financial Visualization:** `plotly` 6.3+ (custom dark-theme interactive financial charts, overlays, histograms)
- **Static Graphics & Publishing:** `matplotlib` 3.10+ (publication figures), `reportlab` 5.1+ (dynamic PDF research reporting)
- **Quality Assurance & Testing:** `pytest` 8.4+ (automated unit and integration test framework)

---

## Data Requirements & Ingestion Standards

The platform ingests trade execution logs exported from backtesting platforms (specifically FX Replay). The expected file is placed locally at:
`data/raw/backtesting-analytics (2).csv`

### Core Schema Requirements:
- **Mandatory Columns:** `id`, `dateStart`, `dateEnd`, `pair`, `rPnL`, `side`, `entryPrice`, `initialSL`, `amount`, `status`, `avgClosePrice`, `initialBalance`, `currentRealizedBalance`.
- **Trading Frictions:** Trading costs (spreads and slippage) are incorporated directly into executed fill prices (`entryPrice` and `avgClosePrice`). Realized net cash flows are accounted for in `rPnL`.
- **Integrity Gates:** `load_trade_data()` strictly enforces unique trade ID checks, filters for closed trades (`status == 'closed'`), orders records chronologically, and validates non-negative durations (`(dateEnd - dateStart) >= 0`).

Refer to [docs/data_dictionary.md](docs/data_dictionary.md) for full column definitions, physical units, and derived variable derivations.

---

## Installation & Quickstart Guide

### 1. Clone the Repository
```bash
git clone https://github.com/hematicalmat/xauusd-trading-performance-dashboard.git
cd xauusd-trading-performance-dashboard
```

### 2. Create and Activate a Virtual Environment
```bash
# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Production Dependencies
```bash
pip install -r requirements.txt
```

### 4. Launch the Streamlit Dashboard
```bash
streamlit run dashboard/app.py
```
Open your browser and navigate to `http://localhost:8501`.

### 5. Execute the Automated Test Suite
```bash
python3 -m pytest -v
```

---

## Automated Testing & Accounting Verification

The repository is backed by **42 automated unit tests** in `pytest` validating calculation correctness, edge cases, and accounting proofs:

```text
tests/test_monte_carlo.py ..........                                     [ 23%]
tests/test_performance.py ......                                         [ 38%]
tests/test_regime.py .........                                           [ 59%]
tests/test_risk_engine.py ..........                                     [ 83%]
tests/test_strategy_analysis.py .......                                   [100%]

============================== 42 passed in 4.00s ==============================
```

### Key Verification Assurances:
- **Machine Precision Accounting:** Proves zero capital leakage down to floating-point epsilon ($7.28 \times 10^{-12}$).
- **Resilience Testing:** Validates analytical behavior on 100% loss runs, 100% win runs, empty trade logs, and breakeven exits.
- **Zero Look-Ahead Bias:** Asserts that regime classifications strictly reference completed candle closes.

---

## Limitations & Institutional Disclaimer

### 1. Simulated Backtest Environment
This research evaluates historical simulated backtesting trade records generated on the FX Replay platform. While FX Replay utilizes real historical tick data, simulated executions cannot fully replicate live market microstructure frictions, discretionary emotional execution deviations, or exchange server connectivity latency.

### 2. Execution Friction & Spread Volatility
Spread markups and slippage in the backtest are modeled via fixed platform presets. In live market environments—particularly during high-impact macroeconomic releases (FOMC, NFP, CPI) or market opening gaps—spreads on Spot Gold widen considerably, and execution slippage may exceed backtested parameters.

### 3. Overnight Financing & Swaps
The dataset does not account for overnight swap or rollover financing fees. Positions held across daily bank rollover (22:00 UTC) may incur financing debits that affect net realized returns.

### 4. Sample Size & Temporal Window
The empirical findings reflect a discrete sample of 171 closed trade executions. While statistically adequate for trade-level payoff modeling, 171 trades represent a finite market regime window. Extended periods of low gold volatility could prolong drawdown duration.

### 5. IID Assumption in Bootstrap Resampling
The Monte Carlo bootstrap engine assumes trade outcomes are independently and identically distributed (IID). In live financial markets, consecutive trades often exhibit autocorrelation, volatility clustering, and regime dependency.

### 6. Academic & Portfolio Scope
This software is developed strictly for academic research, risk management analysis, and technical portfolio demonstration. It does not constitute financial, investment, legal, or tax advice. Past or simulated performance is not indicative of future market returns.

---

## Author & Contact

Developed as an institutional-grade quantitative finance and algorithmic trading research project.  
- **Repository:** [https://github.com/hematicalmat/xauusd-trading-performance-dashboard](https://github.com/hematicalmat/xauusd-trading-performance-dashboard)  
- **Project Name:** XAUUSD Quantitative Trading Performance Dashboard
