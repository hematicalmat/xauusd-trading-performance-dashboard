# XAUUSD Quantitative Trading Performance Dashboard

[![Python](https://img.shields.io/badge/Python-3.13+-blue.svg)](https://www.python.org/)
[![Pytest](https://img.shields.io/badge/Tests-42%20Passed-brightgreen.svg)](https://pytest.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit%201.51-red.svg)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Visuals-Plotly%206.3-orange.svg)](https://plotly.com/)
[![Asset](https://img.shields.io/badge/Asset-XAUUSD%20Spot%20Gold-gold.svg)]()
[![Design](https://img.shields.io/badge/Theme-Institutional%20Midnight%20Black%20%26%20Gold-090B10.svg)]()

A production-grade, minimalist quantitative financial analytics platform and research system developed in Python. Engineered to audit, analyze, and visualize systematic trading performance on Spot Gold (**XAUUSD**), demonstrating institutional-grade quantitative finance knowledge, rigorous accounting integrity, and clean software architecture.

---

## Table of Contents
- [Executive Overview](#executive-overview)
- [Key Performance Metrics](#key-performance-metrics)
- [Strategy Edge & Asymmetric Mechanics](#strategy-edge--asymmetric-mechanics)
- [Interactive 4-Page Dashboard Architecture](#interactive-4-page-dashboard-architecture)
- [System Architecture](#system-architecture)
- [Technologies & Libraries](#technologies--libraries)
- [Installation & Quickstart](#installation--quickstart)
- [Automated Testing & Accounting Verification](#automated-testing--accounting-verification)
- [Data Privacy & Confidentiality Notice](#data-privacy--confidentiality-notice)

---

## Executive Overview

Systematic strategies with sub-20% win rates are frequently misunderstood by retail traders yet form the bedrock of institutional trend-following portfolios. This project provides a full-stack performance audit and interactive dashboard evaluated against **171 verified closed trade executions** in Spot Gold (**XAUUSD**) from the FX Replay backtesting engine.

### Core Objectives:
1. **Mathematical Accounting Rigor:** Vectorized calculation of closed-trade performance metrics reconciling machine epsilon discrepancies ($7.28 \times 10^{-12}$) between cumulative trade-level P&L and terminal balance progression.
2. **Asymmetric Payoff Analysis:** In-depth modeling of how an **18.71% win rate** produces a **+191.67% net return** via disciplined stop truncation and high-volatility trend expansion.
3. **Robust Risk Management:** Analysis of maximum peak-to-trough drawdown (**4.45%** or **$971.42**), recovery factor (**19.73**), and drawdown survival across 35 consecutive losses.
4. **Institutional UX:** Clean, minimalist financial web dashboard built with Streamlit and Plotly adhering to institutional aesthetic principles (midnight black `#090B10`, charcoal panels `#171C25`, premium gold `#D9B65D`, teal `#2DD4BF`, soft red `#F87171`).

---

## Key Performance Metrics

All metrics are derived directly from empirical, verified execution records without synthetic inflation or curve-fitting:

| Performance Indicator | Verified Result | Institutional Significance |
| :--- | :--- | :--- |
| **Inception Account Capital** | **$10,000.00** | Initial balance baseline |
| **Terminal Realized Capital** | **$29,167.28** | Balance at conclusion of 171 closed trades |
| **Total Net Realized Profit** | **+$19,167.28** | Cumulative net gain (**+191.67% Return**) |
| **Total Completed Trades** | **171** | Zero duplicate IDs; 100% closed trades audited |
| **Winning Trades (Wins)** | **32 (18.71%)** | 18.93% excluding breakeven trades |
| **Losing Trades (Losses)** | **137 (80.12%)** | Strictly controlled stop-loss executions |
| **Breakeven Trades** | **2 (1.17%)** | Exact $0.00 P&L exits |
| **Profit Factor** | **6.5605** | Gross Profit ($22,614.47) / Gross Loss ($3,447.19) |
| **Payoff Ratio (Avg Win / \|Avg Loss\|)** | **28.09 : 1** | Average win of **$706.70** vs average loss of **$25.16** |
| **Expectancy Per Trade** | **+$112.09** | Positive expected value across all executed trades |
| **Average Risk-to-Reward (Wins)** | **3.23 R** | 1.72 R across all 171 trades |
| **Maximum Drawdown ($)** | **$971.42** | Dollar peak-to-trough decline |
| **Maximum Drawdown (%)** | **4.45%** | Capital preserved through 35 consecutive losses |
| **Recovery Factor** | **19.73** | Net Profit / Maximum Dollar Drawdown |
| **Accounting Discrepancy** | **$7.28 \times 10^{-12}$** | Exact machine epsilon reconciliation |

---

## Strategy Edge & Asymmetric Mechanics

### Why Does an 18.71% Win Rate Yield a +191.67% Return?
The mathematical edge of the strategy is rooted in **positive payoff asymmetry**:
$$\text{Breakeven Win Rate} = \frac{1}{1 + \text{Payoff Ratio}} = \frac{1}{1 + 28.09} \approx 3.44\%$$

Because the strategy requires only a **3.44% win rate** to break even, an achieved win rate of **18.71%** generates substantial statistical edge:
1. **Aggressive Stop Truncation:** Across 137 losing trades, the average loss was rigidly held to **-$25.16**, preventing single-trade catastrophic drawdown.
2. **Uncapped Trend Expansion:** 32 winning breakout trades reached an average gain of **+$706.70**, meaning a single winning trade pays for over 28 consecutive full-sized losses.
3. **Directional Conviction (Short Alpha):** Short (SELL) executions demonstrated remarkable efficacy:
   - **SELL (Short):** 48 trades, **25.00% Win Rate**, **10.71 Profit Factor**, **+$177.07 Expectancy/Trade**
   - **BUY (Long):** 123 trades, **16.26% Win Rate**, **5.15 Profit Factor**, **+$86.73 Expectancy/Trade**

---

## Interactive 4-Page Dashboard Architecture

The frontend is implemented in `dashboard/app.py` as a focused, 4-page institutional portal:

1. **Overview Page**
   - In-depth research context banner detailing sample size, inception capital, and strategy characteristics.
   - 4 high-contrast KPI metric cards (Net Profit, Total Trades, Win Rate, Profit Factor).
   - Large interactive Plotly equity curve with high-water mark tracking and soft gold gradient fill.
   - Strategic takeaways highlighting drawdown preservation.

2. **Performance Page**
   - Gross profit (+$22,614.47 in emerald green) and gross loss (-$3,447.19 in ruby red) cards.
   - Outcome distribution donut chart (Wins, Losses, Breakeven).
   - Realized P&L histogram with color-coded positive (green) and negative (red) distributions.
   - Comprehensive audit table covering returns, recovery factor, and holding durations.

3. **Trade History Page**
   - Financial terminal-style trade execution log with real-time summary badges.
   - Directional badges (`🟢 BUY` vs `🔴 SELL`) and color-coded realized P&L values.
   - Dynamic filters by trade direction (BUY/SELL), outcome (Wins/Losses/BE), and ID/Price search.
   - One-click CSV export of filtered trade sets.

4. **Strategy Diagnostics Page**
   - Average Win, Average Loss, Payoff Ratio, and Average R:R cards.
   - Side-by-side comparative breakdown of Long vs Short executions across 8 quantitative metrics.
   - Grouped visual comparison of Profit Factor, Win Rate, and Expectancy.
   - Quantitative thesis explaining edge mechanics and risk containment.

---

## System Architecture

```text
project-trading/
├── .gitignore                         # Comprehensive git rules (protects private data)
├── README.md                          # Institutional project documentation
├── requirements.txt                   # Production package dependencies
├── dashboard/
│   └── app.py                         # 4-page Streamlit & Plotly institutional dashboard
├── data/
│   └── raw/
│       ├── .gitkeep                   # Preserves directory in version control
│       ├── README.md                  # Confidentiality & data placement guide
│       └── backtesting-analytics (2).csv  # (Git-ignored) Proprietary trade log
├── docs/
│   ├── data_dictionary.md             # 22-column schema definitions & units
│   └── methodology.md                 # Mathematical proofs & accounting derivations
├── reports/
│   ├── data_inspection.txt            # Stage 1 data inspection report
│   ├── performance_report.txt         # Stage 2 quantitative performance audit
│   ├── risk_management_report.txt     # Stage 3 risk & sizing analysis
│   ├── monte_carlo_report.txt         # Stage 4 Monte Carlo bootstrap report
│   ├── monte_carlo_balance_distribution.png
│   ├── monte_carlo_equity_paths.png
│   └── research_report.pdf            # 5-page publication-grade PDF research paper
├── src/
│   ├── inspect_data.py                # Data validation script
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
    ├── test_performance.py            # Performance calculation unit tests
    ├── test_strategy_analysis.py      # Strategy analysis unit tests
    ├── test_risk_engine.py            # Risk engine & position sizing tests
    ├── test_monte_carlo.py            # Monte Carlo simulation tests
    └── test_regime.py                 # Market regime & look-ahead tests
```

---

## Technologies & Libraries

- **Language:** Python 3.13+
- **Data Engineering:** `pandas` (vectorized manipulation, time-series indexing), `numpy` (high-performance numerical arrays)
- **Scientific Computing & Statistics:** `scipy` (percentiles, distribution modeling, bootstrapping)
- **Interactive Visualization:** `plotly` (custom dark-theme financial charts, overlays, histograms), `streamlit` (reactive web application)
- **Reporting & Export:** `matplotlib` (publication figures), `reportlab` (dynamic multi-page PDF generation)
- **Quality Assurance:** `pytest` (unit and integration test automation)

---

## Installation & Quickstart

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/xauusd-trading-dashboard.git
cd xauusd-trading-dashboard
```

### 2. Create and Activate Virtual Environment
```bash
# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Launch the Dashboard
```bash
streamlit run dashboard/app.py
```
Access the application in your browser at `http://localhost:8501`.

### 5. Run the Test Suite
```bash
python3 -m pytest -v
```

---

## Automated Testing & Accounting Verification

The repository includes a comprehensive automated test suite consisting of **42 unit tests** across all core modules:

```text
tests/test_performance.py ........                                      [ 19%]
tests/test_strategy_analysis.py ........                                 [ 38%]
tests/test_risk_engine.py ..........                                     [ 61%]
tests/test_monte_carlo.py ..........                                     [ 85%]
tests/test_regime.py ......                                              [100%]

============================== 42 passed in 4.26s ==============================
```

### Key Verification Assurances:
- **Epsilon Discrepancy:** Proves zero double-counting down to floating-point precision ($7.28 \times 10^{-12}$).
- **Edge-Case Resilience:** Tests behavior on 100% loss series, 100% win series, empty trade logs, and breakeven exits.
- **Look-Ahead Prevention:** Validates that regime classifications strictly use historical candle closes.

---

## Data Privacy & Confidentiality Notice

To comply with professional standards and proprietary asset management agreements:
- **Proprietary Trade Data:** The raw backtest CSV contains proprietary trade execution parameters and is strictly excluded from version control via `.gitignore`.
- **Zero Fabrication:** All performance statistics, formulas, and visual metrics reported in documentation, tests, and the dashboard reflect authentic, unpadded calculations.

---

## Author & Contact

Developed as an institutional-grade quantitative finance and algorithmic trading research project.  
For inquiries, methodology discussions, or recruitment:
- **GitHub:** [https://github.com](https://github.com)
- **Project:** XAUUSD Quantitative Trading Performance Dashboard
