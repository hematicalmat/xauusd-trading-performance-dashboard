"""
Unit tests for Strategy Analysis Engine.
File: tests/test_strategy_analysis.py
"""

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.analytics.strategy_analysis import (
    DurationBucket,
    RiskRewardBucket,
    SidePerformance,
    StrategyAnalysisResult,
    StrategyAnalyzer,
    run_strategy_analysis,
)
from src.regime.regime_classifier import OHLCDataStatus


@pytest.fixture
def actual_csv_path():
    base_dir = Path(__file__).resolve().parent.parent
    return base_dir / "data" / "raw" / "backtesting-analytics (2).csv"


@pytest.fixture
def synthetic_trades():
    return pd.DataFrame({
        "id": [1, 2, 3, 4],
        "dateStart": [
            "2026-05-01 10:00:00",
            "2026-05-01 10:05:00",
            "2026-05-01 11:00:00",
            "2026-05-01 12:00:00",
        ],
        "dateEnd": [
            "2026-05-01 10:01:00",  # 60s
            "2026-05-01 10:10:00",  # 300s
            "2026-05-01 11:30:00",  # 1800s
            "2026-05-01 14:00:00",  # 7200s
        ],
        "side": ["buy", "buy", "sell", "sell"],
        "entryPrice": [4600.0, 4600.0, 4600.0, 4600.0],
        "initialSL": [4599.0, 4599.0, 4601.0, 4601.0],
        "amount": [25, 25, 25, 25],
        "rPnL": [100.0, -25.0, 200.0, -25.0],
        "status": ["closed"] * 4,
        "initialBalance": [10000.0] * 4,
    })


# Test 1: BUY vs SELL Execution Analysis on Actual CSV
def test_buy_vs_sell_actual(actual_csv_path):
    assert actual_csv_path.exists()
    analyzer = StrategyAnalyzer(trades_input=actual_csv_path)
    buy, sell = analyzer.analyze_buy_vs_sell()

    # Total counts
    assert buy.total_trades == 123
    assert sell.total_trades == 48
    assert buy.total_trades + sell.total_trades == 171

    # Net PnL reconciliation
    assert buy.total_net_pnl == pytest.approx(10668.10, abs=0.1)
    assert sell.total_net_pnl == pytest.approx(8499.18, abs=0.1)
    assert buy.total_net_pnl + sell.total_net_pnl == pytest.approx(19167.28, abs=0.1)

    # Win rates and profit factors
    assert buy.win_rate_pct == pytest.approx(16.26, abs=0.1)
    assert sell.win_rate_pct == pytest.approx(25.00, abs=0.1)
    assert buy.profit_factor == pytest.approx(5.15, abs=0.1)
    assert sell.profit_factor == pytest.approx(10.71, abs=0.1)


# Test 2: Holding Duration Analysis on Actual CSV
def test_duration_buckets_and_correlation(actual_csv_path):
    analyzer = StrategyAnalyzer(trades_input=actual_csv_path)
    buckets, p_corr, s_corr = analyzer.analyze_by_holding_duration()

    assert len(buckets) > 0
    total_trades_in_buckets = sum(b.trades_count for b in buckets)
    assert total_trades_in_buckets == 171

    # Correlation must be within [-1, 1] and positive for this dataset
    assert -1.0 <= p_corr <= 1.0
    assert -1.0 <= s_corr <= 1.0
    assert p_corr > 0.15  # Longer trades correlate with runner profits


# Test 3: Risk-to-Reward Category Bucketing
def test_risk_reward_category_bucketing(actual_csv_path):
    analyzer = StrategyAnalyzer(trades_input=actual_csv_path)
    rr_buckets = analyzer.analyze_by_risk_reward_category()

    assert len(rr_buckets) > 0
    total_trades_in_rr = sum(b.trades_count for b in rr_buckets)
    assert total_trades_in_rr == 171

    total_pnl_in_rr = sum(b.total_pnl for b in rr_buckets)
    assert total_pnl_in_rr == pytest.approx(19167.28, abs=0.1)

    # Total percentage must sum to ~100%
    total_pct = sum(b.pnl_percentage_of_total for b in rr_buckets)
    assert total_pct == pytest.approx(100.0, abs=0.1)


# Test 4: Statistical Moments & Risk Distribution
def test_distribution_moments_actual(actual_csv_path):
    analyzer = StrategyAnalyzer(trades_input=actual_csv_path)
    moments = analyzer.analyze_distributions()

    # Highly positive skewness due to large right tail (runners up to 82R)
    assert moments["pnl_skewness"] > 2.0
    # Heavy tail kurtosis
    assert moments["pnl_kurtosis"] > 5.0
    # VaR 95% is approximately $25.33 (reflecting the ~$25 fixed loss)
    assert moments["historical_var_95"] == pytest.approx(25.33, abs=0.5)


# Test 5: Regime Integration When OHLC is Pending
def test_regime_integration_pending(actual_csv_path):
    analyzer = StrategyAnalyzer(trades_input=actual_csv_path, ohlc_source="non_existent.csv")
    regime_res = analyzer.analyze_by_regime()

    assert regime_res.status == OHLCDataStatus.PENDING_OHLC_DATA
    assert not regime_res.is_available
    assert regime_res.regime_performance is None


# Test 6: Regime Integration With Genuine OHLC DataFrame
def test_regime_integration_with_ohlc(synthetic_trades):
    # Create matching synthetic OHLC
    timestamps = pd.date_range("2026-05-01 09:00:00", periods=400, freq="1min")
    ohlc_df = pd.DataFrame({
        "timestamp": timestamps,
        "open": 4600.0,
        "high": 4605.0,
        "low": 4595.0,
        "close": 4602.0,
        "volume": 500,
    })

    analyzer = StrategyAnalyzer(trades_input=synthetic_trades, ohlc_source=ohlc_df)
    regime_res = analyzer.analyze_by_regime()

    assert regime_res.status == OHLCDataStatus.AVAILABLE
    assert regime_res.is_available
    assert regime_res.regime_performance is not None
    assert len(regime_res.regime_performance) > 0


# Test 7: Full Analysis Runner End-to-End
def test_run_full_analysis(actual_csv_path):
    analyzer = StrategyAnalyzer(trades_input=actual_csv_path)
    res = analyzer.run_full_analysis()

    assert isinstance(res, StrategyAnalysisResult)
    assert res.buy_performance.total_trades == 123
    assert res.sell_performance.total_trades == 48
    assert len(res.duration_buckets) > 0
    assert len(res.rr_buckets) > 0
    assert res.regime_analysis.status == OHLCDataStatus.PENDING_OHLC_DATA

