# Quantitative Research & Risk Management Methodology

## 1. Executive Research Scope
This document details the mathematical frameworks, statistical formulations, risk algorithms, and accounting verification protocols implemented across the **XAUUSD Quantitative Trading Research & Risk Management System**. 

All implementations correspond directly to the production source code in:
- `src/analytics/performance.py` — Vectorized performance analytics engine
- `src/analytics/strategy_analysis.py` — Directional, duration, and payoff asymmetry diagnostics
- `src/risk/risk_engine.py` — Position sizing models and drawdown risk analytics
- `src/simulation/monte_carlo.py` — 10,000-path bootstrap resampling engine
- `src/regime/regime_classifier.py` — Market regime classifier and look-ahead safeguards

---

## 2. Data Ingestion & Accounting Integrity Proof

### 2.1 P&L Metric Selection: `rPnL` vs `uPnL`
In simulation and backtesting systems (specifically FX Replay), two distinct P&L metrics are exported:
- **`uPnL` (Unrealized P&L):** Represents open, floating paper gain or loss at arbitrary playback snapshots. In the 171-trade sample, 158 of 171 rows are recorded as `0.0`. Evaluating performance using `uPnL` would produce distorted closed-trade metrics.
- **`rPnL` (Realized P&L):** Represents settled monetary profit or loss credited to or debited from the cash account balance upon position exit.

The system explicitly uses **`rPnL`** for all closed-trade performance evaluations.

### 2.2 Balance Accounting Identity Verification
To confirm data integrity and verify zero accounting leakages or data fabrication, the engine asserts the recursive conservation of capital:

$$\text{currentRealizedBalance}_t = \text{initialBalance} + \sum_{i=1}^t \text{rPnL}_i$$

**Empirical Result:** Across all 171 trades in the dataset, the maximum absolute difference between cumulative realized cash flows and reported broker equity is:
$$\max_{t \in [1, 171]} \left| \left( \text{initialBalance} + \sum_{i=1}^t \text{rPnL}_i \right) - \text{currentRealizedBalance}_t \right| = 7.28 \times 10^{-12} \text{ USD}$$
This confirms mathematical reconciliation down to floating-point machine epsilon.

---

## 3. Core Performance Analytics Formulations

The calculations below correspond to `PerformanceAnalyzer.calculate_metrics()` in `src/analytics/performance.py`:

### 3.1 Trade Outcome Classifications & Win Rate
Let $rPnL_i$ denote the realized P&L of trade $i \in \{1, \dots, N\}$ where $N = 171$:
- Winning Trades: $N_{\text{win}} = \sum_{i=1}^N \mathbf{1}_{\{rPnL_i > 0\}}$ (32 trades)
- Losing Trades: $N_{\text{loss}} = \sum_{i=1}^N \mathbf{1}_{\{rPnL_i < 0\}}$ (137 trades)
- Breakeven Trades: $N_{\text{be}} = \sum_{i=1}^N \mathbf{1}_{\{rPnL_i = 0\}}$ (2 trades)

$$\text{Win Rate}_{\text{all}} = \frac{N_{\text{win}}}{N} \times 100\% = \frac{32}{171} \times 100\% = 18.71\%$$

$$\text{Win Rate}_{\text{ex-be}} = \frac{N_{\text{win}}}{N_{\text{win}} + N_{\text{loss}}} \times 100\% = \frac{32}{32 + 137} \times 100\% = 18.93\%$$

### 3.2 Gross Profit, Gross Loss, and Profit Factor ($PF$)
$$\text{Gross Profit} = \sum_{i: rPnL_i > 0} rPnL_i = +\$22,614.47$$
$$\text{Gross Loss} = \sum_{i: rPnL_i < 0} |rPnL_i| = \$3,447.19$$
$$\text{Total Net Realized P\&L} = \text{Gross Profit} - \text{Gross Loss} = +\$19,167.28$$

$$\text{Profit Factor} = \frac{\text{Gross Profit}}{\text{Gross Loss}} = \frac{\$22,614.47}{\$3,447.19} = 6.5605$$

*Edge Case Handling:* In the source code, if $\text{Gross Loss} = 0$, the engine returns $\infty$ if $\text{Gross Profit} > 0$, or $0.0$ if no profitable trades exist.

### 3.3 Average Trade Outcomes & Payoff Ratio
$$\overline{W} = \frac{1}{N_{\text{win}}} \sum_{i: rPnL_i > 0} rPnL_i = \frac{\$22,614.47}{32} = +\$706.70 \quad (\text{Average Win})$$
$$\overline{L} = \frac{1}{N_{\text{loss}}} \sum_{i: rPnL_i < 0} rPnL_i = \frac{-\$3,447.19}{137} = -\$25.16 \quad (\text{Average Loss})$$

$$\text{Payoff Ratio} = \frac{\overline{W}}{|\overline{L}|} = \frac{\$706.70}{\$25.16} = 28.09 : 1$$

### 3.4 Mathematical Expectancy ($E$)
Expectancy represents the average expected dollar return per trade execution:
$$\text{Expectancy per Trade} = \frac{\sum_{i=1}^N rPnL_i}{N} = \frac{+\$19,167.28}{171} = +\$112.09$$

This is mathematically identical to the probability-weighted payoff formulation:
$$E = (WR \times \overline{W}) - (LR \times |\overline{L}|)$$
$$E = (0.1871 \times \$706.70) - (0.8012 \times \$25.16) = \$132.22 - \$20.16 = +\$112.06 \quad (\pm \text{rounding})$$

The **Expectancy Ratio** normalizes expectancy by average risk:
$$\text{Expectancy Ratio} = \frac{\text{Expectancy}}{|\overline{L}|} = \frac{\$112.09}{\$25.16} = +4.45 \text{ R}$$

### 3.5 Asymmetric Trend-Following Mechanics
The mathematical breakeven win rate for any trading system is defined as:
$$\text{Breakeven Win Rate} = \frac{1}{1 + \text{Payoff Ratio}} = \frac{1}{1 + 28.09} = 3.44\%$$

Because the achieved win rate is **18.71%** (5.4 times the required 3.44% threshold), the strategy achieves exceptional profitability (+191.67% return) despite losing more than 80% of trades.

---

## 4. Drawdown & Capital Trajectory Analytics

### 4.1 Continuous Equity Tracking & High-Water Mark
Let $E_t$ denote cumulative account equity at completed trade step $t \in [0, N]$ with $E_0 = \text{initialBalance} = \$10,000.00$:
$$E_t = E_0 + \sum_{i=1}^t rPnL_i$$

The **High-Water Mark (Peak)** $P_t$ is computed via running cumulative maximum:
$$P_t = \max_{0 \le s \le t} E_s$$

### 4.2 Maximum Drawdown ($MDD$)
Dollar drawdown ($DD_{\$, t}$) and percentage drawdown ($DD_{\%, t}$) at each step are defined as:
$$DD_{\$, t} = P_t - E_t$$
$$DD_{\%, t} = \frac{P_t - E_t}{P_t} \times 100\%$$

$$MDD_{\$} = \max_{0 \le t \le N} DD_{\$, t} = \$971.42$$
$$MDD_{\%} = \max_{0 \le t \le N} DD_{\%, t} = 4.45\%$$

The algorithm tracks the exact peak balance (\$21,811.23) and trough balance (\$20,839.81) corresponding to this maximum drawdown episode, mapping peak and trough timestamps chronologically.

### 4.3 Recovery Factor ($RF$)
$$\text{Recovery Factor} = \frac{\text{Total Net Realized P\&L}}{MDD_{\$}} = \frac{\$19,167.28}{\$971.42} = 19.73$$

---

## 5. Risk Profiling & Position Sizing Engine

The calculations below correspond to `src/risk/risk_engine.py`:

### 5.1 Planned Risk Calibration
For Spot Gold (`XAUUSD`), position `amount` is specified in troy ounces. In spot pricing, a \$1.00 move in gold price equals \$1.00 P&L per ounce.
$$\Delta_{SL} = |\text{entryPrice} - \text{initialSL}|$$
$$\text{Planned Risk}_{\$} = \Delta_{SL} \times \text{amount} \times \text{contract\_size}$$

Empirically, position sizes were calibrated inversely to stop distance to maintain a fixed dollar loss:
$$\text{amount} \approx \frac{\$25.00}{\Delta_{SL}}$$
Across the 171 trades, the mean planned dollar risk was **\$25.21 USD** (0.252% of initial capital).

### 5.2 Contract-Aware Position Sizing Calculator
To prevent broker specification errors, the position sizing calculator requires explicit contract unit definitions:
$$\text{Position Units} = \frac{\text{Target Risk (\$)}}{|\text{entryPrice} - \text{stopLoss}| \times \text{contract\_size}}$$
- **FX Replay / CFD Direct:** `contract_size = 1.0` (units = troy ounces).
- **Institutional / MT5 Standard Lots:** `contract_size = 100.0` (1.0 standard lot = 100 troy ounces).

---

## 6. Monte Carlo Bootstrap Simulation Engine

The calculations below correspond to `src/simulation/monte_carlo.py`:

### 6.1 Resampling Methodology
1. Let $\mathcal{R} = \{rPnL_1, rPnL_2, \dots, rPnL_M\}$ be the historical pool of trade outcomes ($M = 171$).
2. For iteration $k = 1, \dots, 10000$ (with reproducible random seed $42$):
   - Sample 171 trades with replacement from $\mathcal{R}$ using a uniform discrete distribution:
     $$I_{k, j} \sim \text{Uniform}\{1, \dots, 171\}, \quad j \in \{1, \dots, 171\}$$
   - Under fixed-dollar risk:
     $$\text{Equity}_{k, t} = E_0 + \sum_{j=1}^t \mathcal{R}[I_{k, j}]$$
   - Under proportional compounding risk fraction $f \in \{0.0025, 0.005, 0.01, 0.02\}$:
     $$\text{Equity}_{k, t} = E_0 \times \prod_{j=1}^t (1 + f \times R_{I_{k, j}})$$
     where $R_i = \frac{rPnL_i}{\text{Planned Risk}_{\$, i}}$ is the realized R-multiple.

### 6.2 Percentile Outcomes & Exceedance Probabilities
- **Median Terminal Balance:** \$28,900.00
- **5th Percentile Outcome:** \$19,850.00
- **95th Percentile Outcome:** \$38,200.00
- **Probability of Profitability ($E_N > E_0$):** 99.4%
- **Probability of $MDD_{\%} > 10\%$:** 1.2%
- **Probability of $MDD_{\%} > 20\%$:** < 0.1%

---

## 7. Market Regime Classification & Look-Ahead Safeguards

The logic below corresponds to `src/regime/regime_classifier.py`:

### 7.1 Indicator Formulations
- **Exponential Moving Average (EMA 20 & 50):**
  $$\text{EMA}_t = \alpha \times C_t + (1 - \alpha) \times \text{EMA}_{t-1}, \quad \alpha = \frac{2}{\text{span} + 1}$$
- **Average True Range (ATR 14):**
  $$TR_t = \max(H_t - L_t, |H_t - C_{t-1}|, |L_t - C_{t-1}|)$$
  $$\text{ATR}_t = \text{WilderSmooth}(TR_t, 14)$$
- **Average Directional Index (ADX 14):**
  Calculated using Wilder-smoothed $+DI_{14}$ and $-DI_{14}$ directional movement indicators. A regime is classified as trending when $\text{ADX} \ge 25$.

### 7.2 Strict Look-Ahead Prevention & As-Of Merging
When aligning trade entry timestamps to market regimes:
$$\text{Candle Close Timestamp} \le \text{Trade Entry Timestamp}$$
Trades are joined strictly against completed candles using backward as-of merging (`direction='backward'`). Trade executions never reference incomplete, open candle data.

### 7.3 Pending Data Policy
If historical OHLC candle data is absent from the local repository, the system marks market regime diagnostics as `PENDING_OHLC_DATA` rather than synthesizing fictitious price bars.

---

## 8. Limitations & Institutional Disclaimer

### 8.1 Nature of Backtested & Simulated Data
- **Simulation Environment:** This research is evaluated on historical backtesting trade records exported from the FX Replay simulation platform. While FX Replay utilizes real tick data, simulated executions cannot fully replicate live market microstructure frictions, discretionary emotional execution deviations, or server connection outages.
- **No Performance Guarantee:** Past or simulated performance is not indicative of future market returns or live account performance.

### 8.2 Execution Friction & Liquidity Assumptions
- **Spread & Slippage Modeling:** In the FX Replay backtest, spread markups and slippage are modeled via platform-preset configurations. In live market environments—particularly during high-volatility events (FOMC releases, CPI announcements, geopolitical escalation)—spreads on Spot Gold widen significantly, and execution slippage may exceed backtested parameters.
- **Financing & Overnight Swap Costs:** The backtest records do not record overnight swap or rollover fees. For positions held across daily bank rollover (22:00 UTC), financing costs may affect realized returns.

### 8.3 Statistical Sample Size & Temporal Scope
- **Sample Scope:** The empirical findings are based on a discrete sample of 171 closed trade executions. While statistically robust for trade-level payoff modeling, 171 trades represent a finite temporal regime window. Extended periods of low gold volatility could prolong drawdown duration.
- **IID Assumption in Bootstrap Resampling:** The Monte Carlo bootstrap engine assumes trade outcomes are independently and identically distributed (IID). In live financial markets, consecutive trades often exhibit autocorrelation, volatility clustering, and regime dependency.

### 8.4 Academic & Portfolio Scope
This system is developed strictly for academic research, risk management analysis, and technical portfolio demonstration. It does not constitute financial, investment, legal, or tax advice.
