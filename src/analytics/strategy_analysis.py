"""
Strategy Analysis Engine for Quantitative Trading Research & Risk Management System.
Module: src/analytics/strategy_analysis.py

Implements deep-dive strategy diagnostics:
1. BUY vs SELL comparative execution analysis.
2. Holding duration segmentation and correlation to profitability.
3. Risk-to-Reward (R-multiple) category bucketing and payoff attribution.
4. Win/loss distribution moments (skewness, kurtosis, VaR, CVaR).
5. Market regime performance segmentation (conditional on genuine OHLC availability).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, skew

# Ensure project root is in sys.path
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.analytics.performance import load_trade_data
from src.regime.regime_classifier import MarketRegimeClassifier, RegimeAnalysisResult


@dataclass
class SidePerformance:
    """Performance metrics segmented by trade side (BUY vs SELL)."""

    side: str
    total_trades: int
    winning_trades: int
    losing_trades: int
    breakeven_trades: int
    win_rate_pct: float
    total_net_pnl: float
    gross_profit: float
    gross_loss: float
    profit_factor: float
    average_winning_trade: float
    average_losing_trade: float
    payoff_ratio: float
    expectancy: float
    max_consecutive_losses: int


@dataclass
class DurationBucket:
    """Performance metrics grouped by trade holding duration interval."""

    bucket_name: str
    min_seconds: float
    max_seconds: float
    trades_count: int
    win_rate_pct: float
    total_pnl: float
    avg_pnl: float
    profit_factor: float


@dataclass
class RiskRewardBucket:
    """Payoff attribution grouped by realized R-multiple tiers."""

    tier_name: str
    min_r: float
    max_r: float
    trades_count: int
    total_pnl: float
    pnl_percentage_of_total: float
    win_rate_pct: float


@dataclass
class StrategyAnalysisResult:
    """Consolidated strategy analysis output object."""

    buy_performance: SidePerformance
    sell_performance: SidePerformance
    duration_buckets: List[DurationBucket]
    duration_pnl_pearson_corr: float
    duration_pnl_spearman_corr: float
    rr_buckets: List[RiskRewardBucket]
    pnl_skewness: float
    pnl_kurtosis: float
    historical_var_95: float
    historical_cvar_95: float
    regime_analysis: Optional[RegimeAnalysisResult] = None


class StrategyAnalyzer:
    """
    Quantitative Strategy Diagnostics and Execution Analyzer.
    """

    def __init__(
        self,
        trades_input: Union[str, Path, pd.DataFrame],
        ohlc_source: Optional[Union[str, Path, pd.DataFrame]] = None,
    ) -> None:
        if isinstance(trades_input, (str, Path)):
            self.df, self.metadata = load_trade_data(trades_input)
            self.source_path = str(trades_input)
        elif isinstance(trades_input, pd.DataFrame):
            self.df = trades_input.copy()
            self.metadata = {"raw_rows": len(trades_input)}
            self.source_path = "DataFrame input"
        else:
            raise TypeError("trades_input must be a file path or DataFrame.")

        self.ohlc_source = ohlc_source
        self._prepare_data()

    def _prepare_data(self) -> None:
        """Enrich trade records with duration and R-multiples."""
        df = self.df
        for col in ["dateStart", "dateEnd"]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")

        if "dateStart" in df.columns and "dateEnd" in df.columns:
            df["duration_seconds"] = (df["dateEnd"] - df["dateStart"]).dt.total_seconds()
        else:
            df["duration_seconds"] = 0.0

        # R-multiples
        if "entryPrice" in df.columns and "initialSL" in df.columns and "amount" in df.columns:
            sl_dist = (df["entryPrice"] - df["initialSL"]).abs()
            planned_risk = sl_dist * df["amount"]
            safe_risk = np.where(planned_risk > 1e-6, planned_risk, 25.0)
            df["R_multiple"] = df["rPnL"] / safe_risk
        else:
            df["R_multiple"] = 0.0

    def analyze_buy_vs_sell(self) -> Tuple[SidePerformance, SidePerformance]:
        """Compare execution performance between Long (BUY) and Short (SELL) trades."""
        df = self.df

        def compute_side(side_name: str) -> SidePerformance:
            sub = df[df["side"].astype(str).str.lower() == side_name.lower()]
            n = len(sub)
            if n == 0:
                return SidePerformance(
                    side=side_name.upper(),
                    total_trades=0,
                    winning_trades=0,
                    losing_trades=0,
                    breakeven_trades=0,
                    win_rate_pct=0.0,
                    total_net_pnl=0.0,
                    gross_profit=0.0,
                    gross_loss=0.0,
                    profit_factor=0.0,
                    average_winning_trade=0.0,
                    average_losing_trade=0.0,
                    payoff_ratio=0.0,
                    expectancy=0.0,
                    max_consecutive_losses=0,
                )

            wins = sub[sub["rPnL"] > 0]
            losses = sub[sub["rPnL"] < 0]
            bes = sub[sub["rPnL"] == 0]

            n_wins = len(wins)
            n_losses = len(losses)
            n_bes = len(bes)

            wr = (n_wins / n * 100.0) if n > 0 else 0.0
            tot_pnl = float(sub["rPnL"].sum())
            gp = float(wins["rPnL"].sum())
            gl = abs(float(losses["rPnL"].sum()))
            pf = (gp / gl) if gl > 0 else (float("inf") if gp > 0 else 0.0)

            avg_w = float(wins["rPnL"].mean()) if n_wins > 0 else 0.0
            avg_l = float(losses["rPnL"].mean()) if n_losses > 0 else 0.0
            payoff = (avg_w / abs(avg_l)) if abs(avg_l) > 0 else 0.0
            exp = tot_pnl / n if n > 0 else 0.0

            # Consecutive losses for this side
            signs = np.sign(sub["rPnL"].values)
            cur_streak = 0
            max_loss_streak = 0
            for s in signs:
                if s == -1:
                    cur_streak += 1
                    if cur_streak > max_loss_streak:
                        max_loss_streak = cur_streak
                else:
                    cur_streak = 0

            return SidePerformance(
                side=side_name.upper(),
                total_trades=n,
                winning_trades=n_wins,
                losing_trades=n_losses,
                breakeven_trades=n_bes,
                win_rate_pct=wr,
                total_net_pnl=tot_pnl,
                gross_profit=gp,
                gross_loss=gl,
                profit_factor=pf,
                average_winning_trade=avg_w,
                average_losing_trade=avg_l,
                payoff_ratio=payoff,
                expectancy=exp,
                max_consecutive_losses=max_loss_streak,
            )

        buy_perf = compute_side("buy")
        sell_perf = compute_side("sell")
        return buy_perf, sell_perf

    def analyze_by_holding_duration(self) -> Tuple[List[DurationBucket], float, float]:
        """Segment trade performance by holding duration intervals and compute correlations."""
        df = self.df
        durations = df["duration_seconds"]
        pnls = df["rPnL"]

        pearson_corr = float(durations.corr(pnls))
        spearman_corr = float(durations.corr(pnls, method="spearman"))

        # Define institutional intervals
        intervals = [
            ("Scalp (< 2m)", 0.0, 120.0),
            ("Short (2m - 10m)", 120.0, 600.0),
            ("Intraday (10m - 30m)", 600.0, 1800.0),
            ("Extended (30m - 2h)", 1800.0, 7200.0),
            ("Swing (> 2h)", 7200.0, float("inf")),
        ]

        buckets: List[DurationBucket] = []
        for name, min_s, max_s in intervals:
            if max_s == float("inf"):
                mask = durations >= min_s
            else:
                mask = (durations >= min_s) & (durations < max_s)

            sub = df[mask]
            n = len(sub)
            if n == 0:
                continue

            wins = sub[sub["rPnL"] > 0]
            losses = sub[sub["rPnL"] < 0]
            wr = (len(wins) / n * 100.0)
            tot_pnl = float(sub["rPnL"].sum())
            avg_pnl = float(sub["rPnL"].mean())
            gp = float(wins["rPnL"].sum())
            gl = abs(float(losses["rPnL"].sum()))
            pf = (gp / gl) if gl > 0 else (float("inf") if gp > 0 else 0.0)

            buckets.append(
                DurationBucket(
                    bucket_name=name,
                    min_seconds=min_s,
                    max_seconds=max_s,
                    trades_count=n,
                    win_rate_pct=wr,
                    total_pnl=tot_pnl,
                    avg_pnl=avg_pnl,
                    profit_factor=pf,
                )
            )

        return buckets, pearson_corr, spearman_corr

    def analyze_by_risk_reward_category(self) -> List[RiskRewardBucket]:
        """Segment returns into R-multiple categories to identify profit drivers."""
        df = self.df
        r = df["R_multiple"]
        total_pnl = df["rPnL"].sum()

        tiers = [
            ("Loss: Standard Stop (~ -1R)", -float("inf"), -0.5),
            ("Loss: Early Exit (-0.5R to 0R)", -0.5, -0.001),
            ("Breakeven (0R)", -0.001, 0.001),
            ("Small Win (0R to 5R)", 0.001, 5.0),
            ("Medium Win (5R to 20R)", 5.0, 20.0),
            ("Large Win (20R to 50R)", 20.0, 50.0),
            ("Super Runner (> 50R)", 50.0, float("inf")),
        ]

        buckets: List[RiskRewardBucket] = []
        for name, min_r, max_r in tiers:
            mask = (r >= min_r) & (r < max_r) if max_r != float("inf") else (r >= min_r)
            sub = df[mask]
            n = len(sub)
            if n == 0:
                continue

            sub_pnl = float(sub["rPnL"].sum())
            pnl_share = (sub_pnl / total_pnl * 100.0) if total_pnl != 0 else 0.0
            wr = ((sub["rPnL"] > 0).sum() / n * 100.0)

            buckets.append(
                RiskRewardBucket(
                    tier_name=name,
                    min_r=min_r,
                    max_r=max_r,
                    trades_count=n,
                    total_pnl=sub_pnl,
                    pnl_percentage_of_total=pnl_share,
                    win_rate_pct=wr,
                )
            )

        return buckets

    def analyze_distributions(self) -> Dict[str, float]:
        """Compute statistical moments and risk metrics on trade outcomes."""
        r = self.df["rPnL"].to_numpy(dtype=np.float64)
        pnl_skew = float(skew(r))
        pnl_kurt = float(kurtosis(r))

        # VaR and CVaR at 95%
        var_95 = float(-np.percentile(r, 5))
        cvar_95 = float(-r[r <= np.percentile(r, 5)].mean())

        return {
            "pnl_skewness": pnl_skew,
            "pnl_kurtosis": pnl_kurt,
            "historical_var_95": var_95,
            "historical_cvar_95": cvar_95,
        }

    def analyze_by_regime(self) -> RegimeAnalysisResult:
        """Analyze trades segmented by market regime (conditional on genuine OHLC)."""
        classifier = MarketRegimeClassifier(ohlc_source=self.ohlc_source)
        return classifier.analyze_trades_by_regime(self.df)

    def run_full_analysis(self) -> StrategyAnalysisResult:
        """Execute complete strategy analysis workflow."""
        buy_perf, sell_perf = self.analyze_buy_vs_sell()
        duration_buckets, p_corr, s_corr = self.analyze_by_holding_duration()
        rr_buckets = self.analyze_by_risk_reward_category()
        dist_metrics = self.analyze_distributions()
        regime_res = self.analyze_by_regime()

        return StrategyAnalysisResult(
            buy_performance=buy_perf,
            sell_performance=sell_perf,
            duration_buckets=duration_buckets,
            duration_pnl_pearson_corr=p_corr,
            duration_pnl_spearman_corr=s_corr,
            rr_buckets=rr_buckets,
            pnl_skewness=dist_metrics["pnl_skewness"],
            pnl_kurtosis=dist_metrics["pnl_kurtosis"],
            historical_var_95=dist_metrics["historical_var_95"],
            historical_cvar_95=dist_metrics["historical_cvar_95"],
            regime_analysis=regime_res,
        )


def run_strategy_analysis(
    trades_path: Optional[Union[str, Path]] = None,
    ohlc_path: Optional[Union[str, Path]] = None,
) -> StrategyAnalysisResult:
    """Convenience runner for strategy diagnostics."""
    if trades_path is None:
        trades_path = _PROJECT_ROOT / "data" / "raw" / "backtesting-analytics (2).csv"
    analyzer = StrategyAnalyzer(trades_input=trades_path, ohlc_source=ohlc_path)
    return analyzer.run_full_analysis()


if __name__ == "__main__":
    res = run_strategy_analysis()
    print("Strategy Analysis successfully executed.")
    print(f"BUY: {res.buy_performance.total_trades} trades, Net PnL: ${res.buy_performance.total_net_pnl:,.2f}, PF: {res.buy_performance.profit_factor:.2f}")
    print(f"SELL: {res.sell_performance.total_trades} trades, Net PnL: ${res.sell_performance.total_net_pnl:,.2f}, PF: {res.sell_performance.profit_factor:.2f}")
    print(f"Holding Duration vs PnL Correlation: Pearson={res.duration_pnl_pearson_corr:.4f}, Spearman={res.duration_pnl_spearman_corr:.4f}")
    print(f"Regime Analysis Status: {res.regime_analysis.status.value}")

