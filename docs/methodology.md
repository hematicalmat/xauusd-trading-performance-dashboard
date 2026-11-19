# Quantitative Research & Risk Management Methodology

## 1. Executive Research Scope
This document details the mathematical frameworks, statistical methodologies, accounting reconciliation proofs, and risk management algorithms implemented in the **XAUUSD Quantitative Trading Research & Risk Management System**.

---

## 2. Data Ingestion & Accounting Integrity Proof

### 2.1 P&L Metric Selection: `rPnL` vs `uPnL`
In retail backtesting platforms (specifically FX Replay), two P&L fields are exported:
- **`uPnL` (Unrealized P&L)**: Represents floating, open paper gain/loss at arbitrary snapshot points during backtest playback. In the dataset, 158 of 171 rows are recorded as `0.0`.
- **`rPnL` (Realized P&L)**: Represents settled, closed monetary profit and loss credited or debited to the account balance upon position exit.

### 2.2 Balance Accounting Identity
To confirm complete data integrity and rule out data fabrication or accounting leakages, the engine continuously verifies the following recursive accounting identity:

$$\text{currentRealizedBalance}_t = \text{initialBalance} + \sum_{i=1}^t \text{rPnL}_i$$

**Empirical Result**: Across all 171 trades in the dataset:
$$\max_{t \in [1, 171]} \left| \left( \text{initialBalance} + \sum_{i=1}^t \text{rPnL}_i \right) - \text{currentRealizedBalance}_t \right| = 7.28 \times 10^{-12} \text{ USD}$$
This confirms exact mathematical reconciliation down to floating-point machine precision.

---

## 3. Core Quantitative Performance Metrics

### 3.1 Win Rate ($WR$)
$$\text{Win Rate}_{\text{all}} = \frac{N_{\text{win}}}{N_{\text{total}}} \times 100\%$$
$$\text{Win Rate}_{\text{ex-be}} = \frac{N_{\text{win}}}{N_{\text{win}} + N_{\text{loss}}} \times 100\%$$
where $N_{\text{win}} = \sum \mathbf{1}_{\{rPnL > 0\}}$, $N_{\text{loss}} = \sum \mathbf{1}_{\{rPnL < 0\}}$, and $N_{\text{be}} = \sum \mathbf{1}_{\{rPnL = 0\}}$.

### 3.2 Profit Factor ($PF$)
$$\text{Profit Factor} = \frac{\sum_{i: rPnL_i > 0} rPnL_i}{\sum_{i: rPnL_i < 0} |rPnL_i|}$$

### 3.3 Payoff Ratio & Average Trade Metrics
$$\overline{W} = \frac{1}{N_{\text{win}}} \sum_{i: rPnL_i > 0} rPnL_i \quad (\text{Average Win})$$
$$\overline{L} = \frac{1}{N_{\text{loss}}} \sum_{i: rPnL_i < 0} rPnL_i \quad (\text{Average Loss})$$
$$\text{Payoff Ratio} = \frac{\overline{W}}{|\overline{L}|}$$

### 3.4 Mathematical Expectancy ($E$)
$$\text{Expectancy per Trade} = (WR \times \overline{W}) - (LR \times |\overline{L}|) = \frac{\sum_{i=1}^{N} rPnL_i}{N_{\text{total}}}$$

---

## 4. Risk Profiling & Position Sizing Framework

### 4.1 Planned Dollar Risk vs Realized Loss
For XAUUSD contracts, `amount` represents troy ounces (units) where a \$1.00 move in gold price equals \$1.00 profit/loss per unit.
$$\Delta_{SL} = |\text{entryPrice} - \text{initialSL}|$$
$$\text{Planned Risk}_{\$} = \Delta_{SL} \times \text{amount} \times \text{contract\_size}$$

Empirically, the trader sized positions inversely to stop loss distance to target a fixed nominal risk:
$$\text{amount} \approx \frac{\$25.00}{\Delta_{SL}}$$
yielding an average planned risk of **\$25.21 USD** (0.252% of the \$10,000 initial capital).

### 4.2 Maximum Peak-to-Trough Drawdown ($MDD$)
Let $E_t$ be portfolio equity at trade $t \in [0, N]$ with $E_0 = \text{initialBalance}$.
$$P_t = \max_{0 \le s \le t} E_s \quad (\text{High-Water Mark})$$
$$DD_t = P_t - E_t \quad (\text{Dollar Drawdown})$$
$$DD_{\%, t} = \frac{P_t - E_t}{P_t} \times 100\% \quad (\text{Percentage Drawdown})$$
$$MDD_{\$} = \max_t DD_t, \quad MDD_{\%} = \max_t DD_{\%, t}$$

### 4.3 Recovery Factor ($RF$)
$$\text{Recovery Factor} = \frac{\text{Total Net Realized P\&L}}{MDD_{\$}}$$

### 4.4 Contract-Aware Position Sizing
$$\text{Raw Position Units} = \frac{\text{Target Risk (\$)}}{|\text{entryPrice} - \text{stopLoss}| \times \text{contract\_size}}$$
The calculator never assumes a broker contract size without configuration:
- For FX Replay data: `contract_size = 1.0` (units = troy ounces).
- For retail MT4/MT5 brokers: `contract_size = 100.0` (units = standard lots).

---

## 5. Monte Carlo Bootstrap Simulation Engine

### 5.1 Resampling Algorithm
1. Let $\mathcal{R} = \{rPnL_1, rPnL_2, \dots, rPnL_M\}$ be the historical pool of trade outcomes ($M = 171$).
2. For iteration $k = 1, \dots, 10000$:
   - Draw $M$ trades with replacement from $\mathcal{R}$ using a uniform discrete distribution:
     $$I_{k, j} \sim \text{Uniform}\{1, \dots, M\}, \quad j = 1, \dots, M$$
   - Under fixed-dollar risk:
     $$\text{Equity}_{k, t} = E_0 + \sum_{j=1}^t \mathcal{R}[I_{k, j}]$$
   - Under proportional compounding risk fraction $f \in \{0.0025, 0.005, 0.01, 0.02\}$:
     $$\text{Equity}_{k, t} = E_0 \times \prod_{j=1}^t (1 + f \times R_{I_{k, j}})$$
     where $R_i = \frac{rPnL_i}{\text{Planned Risk}_{\$, i}}$ is the realized R-multiple.
3. Compute distribution moments, confidence intervals (5th, 50th, 95th percentiles), and exceedance probabilities:
   $$P(MDD_{\%} \ge \theta) = \frac{1}{N_{\text{sims}}} \sum_{k=1}^{N_{\text{sims}}} \mathbf{1}_{\{MDD_{\%, k} \ge \theta\}}$$

---

## 6. Market Regime Classification & Look-Ahead Safeguards

### 6.1 Indicator Formulations
- **Exponential Moving Average (EMA)**:
  $$\text{EMA}_t = \alpha \times C_t + (1 - \alpha) \times \text{EMA}_{t-1}, \quad \alpha = \frac{2}{\text{span} + 1}$$
- **Average True Range (ATR)**:
  $$TR_t = \max(H_t - L_t, |H_t - C_{t-1}|, |L_t - C_{t-1}|)$$
  $$\text{ATR}_t = \text{WilderSmooth}(TR_t, 14)$$
- **Average Directional Index (ADX)**:
  $$+DM_t = \begin{cases} H_t - H_{t-1} & \text{if } H_t - H_{t-1} > L_{t-1} - L_t \text{ and } > 0 \\ 0 & \text{otherwise} \end{cases}$$
  $$-DM_t = \begin{cases} L_{t-1} - L_t & \text{if } L_{t-1} - L_t > H_t - H_{t-1} \text{ and } > 0 \\ 0 & \text{otherwise} \end{cases}$$
  $$\text{DX}_t = 100 \times \frac{|+DI_t - -DI_t|}{+DI_t + -DI_t}, \quad \text{ADX}_t = \text{WilderSmooth}(\text{DX}_t, 14)$$

### 6.2 Strict Look-Ahead Bias Prevention
When matching trade entry timestamps to market regimes:
$$\text{Candle Close Timestamp} \le \text{Trade Entry Timestamp}$$
Trades are joined exclusively against the latest **closed and finalized** candle via backward as-of merging (`direction='backward'`).

### 6.3 Pending Data Policy
If genuine OHLC feeds are absent, regime classification returns `PENDING_OHLC_DATA`. Market data and regime performance are **never fabricated**.

