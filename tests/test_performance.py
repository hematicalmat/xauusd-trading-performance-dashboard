"""
Unit tests for Quantitative Performance Analytics Engine.
File: tests/test_performance.py
"""

import math
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.analytics.performance import (
    PerformanceAnalyzer,
    PerformanceMetrics,
    load_trade_data,
    run_pipeline,
)


@pytest.fixture
def actual_csv_path():
    """Path to the actual backtesting analytics CSV file."""
    base_dir = Path(__file__).resolve().parent.parent
    return base_dir / "data" / "raw" / "backtesting-analytics (2).csv"


@pytest.fixture
def synthetic_trades_df():
    """Controlled synthetic dataset for exact mathematical verification."""
    data = {
        "id": [101, 102, 103, 104, 105],
        "dateStart": [
            "2026/05/01 10:00:00",
            "2026/05/01 10:30:00",
            "2026/05/01 11:00:00",
            "2026/05/01 12:00:00",
            "2026/05/01 13:00:00",
        ],
        "dateEnd": [
            "2026/05/01 10:15:00",  # 15 mins (900s)
            "2026/05/01 10:45:00",  # 15 mins (900s)
            "2026/05/01 11:30:00",  # 30 mins (1800s)
            "2026/05/01 12:10:00",  # 10 mins (600s)
            "2026/05/01 13:20:00",  # 20 mins (1200s)
        ],
        "pair": ["XAUUSD"] * 5,
        "uPnL": [0.0, 0.0, 50.0, 0.0, 0.0],
        "rPnL": [100.0, -50.0, 200.0, 0.0, -50.0],
        "side": ["buy", "sell", "buy", "sell", "buy"],
        "status": ["closed", "closed", "closed", "closed", "closed"],
        "avgRiskReward": [2.0, -1.0, 4.0, 0.0, -1.0],
        "initialBalance": [1000.0] * 5,
        "currentRealizedBalance": [1100.0, 1050.0, 1250.0, 1250.0, 1200.0],
    }
    return pd.DataFrame(data)


def test_load_trade_data_filtering_and_deduplication(tmp_path):
    """Test filtering of open trades, duplicate IDs, and duration calculation."""
    csv_file = tmp_path / "test_trades.csv"
    raw_data = pd.DataFrame({
        "id": [1, 2, 2, 3, 4],  # duplicate id 2
        "dateStart": [
            "2026/05/01 10:00:00",
            "2026/05/01 10:30:00",
            "2026/05/01 10:30:00",
            "2026/05/01 11:00:00",
            "2026/05/01 12:00:00",
        ],
        "dateEnd": [
            "2026/05/01 10:10:00",
            "2026/05/01 10:40:00",
            "2026/05/01 10:40:00",
            "2026/05/01 11:15:00",
            "2026/05/01 12:20:00",
        ],
        "status": ["closed", "closed", "closed", "open", "closed"],  # id 3 is open
        "rPnL": [50.0, -20.0, -20.0, 10.0, 30.0],
        "uPnL": [0.0, 0.0, 0.0, 10.0, 0.0],
        "initialBalance": [1000.0] * 5,
    })
    raw_data.to_csv(csv_file, index=False)

    df_cleaned, metadata = load_trade_data(csv_file, require_closed=True, deduplicate_id=True)

    assert metadata["raw_rows"] == 5
    assert metadata["duplicate_ids_removed"] == 1
    assert metadata["open_trades_excluded"] == 1
    assert len(df_cleaned) == 3
    assert list(df_cleaned["id"]) == [1, 2, 4]
    assert (df_cleaned["duration_seconds"] > 0).all()


def test_negative_holding_duration_error(tmp_path):
    """Verify that an invalid negative holding duration raises a ValueError."""
    csv_file = tmp_path / "negative_duration.csv"
    df = pd.DataFrame({
        "id": [1],
        "dateStart": ["2026/05/01 12:00:00"],
        "dateEnd": ["2026/05/01 11:00:00"],  # earlier than start
        "status": ["closed"],
        "rPnL": [10.0],
    })
    df.to_csv(csv_file, index=False)

    with pytest.raises(ValueError, match="negative trade holding durations"):
        load_trade_data(csv_file)


def test_synthetic_performance_metrics_formulas(synthetic_trades_df):
    """Verify exact mathematical correctness of all 14 metrics on synthetic data."""
    analyzer = PerformanceAnalyzer(trades_input=synthetic_trades_df)
    m = analyzer.calculate_metrics()

    # 1. Trade counts
    assert m.total_trades == 5
    assert m.winning_trades == 2
    assert m.losing_trades == 2
    assert m.breakeven_trades == 1

    # 2. Win & loss rates
    assert m.win_rate == pytest.approx(0.40)
    assert m.win_rate_pct == pytest.approx(40.0)
    assert m.loss_rate_pct == pytest.approx(40.0)
    assert m.breakeven_rate_pct == pytest.approx(20.0)
    assert m.win_rate_excluding_breakeven_pct == pytest.approx(50.0)

    # 3. PnL & profitability
    assert m.total_net_pnl == pytest.approx(200.0)
    assert m.gross_profit == pytest.approx(300.0)
    assert m.gross_loss == pytest.approx(100.0)
    assert m.profit_factor == pytest.approx(3.0)
    assert m.average_winning_trade == pytest.approx(150.0)
    assert m.average_losing_trade == pytest.approx(-50.0)
    assert m.payoff_ratio == pytest.approx(3.0)

    # 4. Expectancy
    # Formula: (0.4 * 150) - (0.4 * 50) = 60 - 20 = 40 == 200 / 5
    assert m.expectancy_per_trade == pytest.approx(40.0)

    # 5. Drawdown & Equity curve
    # Initial: 1000
    # Step 1: 1100 (peak 1100, dd 0)
    # Step 2: 1050 (peak 1100, dd 50, dd_pct = 50 / 1100 = 4.54545%)
    # Step 3: 1250 (peak 1250, dd 0)
    # Step 4: 1250 (peak 1250, dd 0)
    # Step 5: 1200 (peak 1250, dd 50, dd_pct = 50 / 1250 = 4.0%)
    assert m.max_drawdown_dollars == pytest.approx(50.0)
    expected_mdd_pct = (50.0 / 1100.0) * 100.0
    assert m.max_drawdown_pct == pytest.approx(expected_mdd_pct)
    assert m.max_drawdown_peak_balance == pytest.approx(1100.0)
    assert m.max_drawdown_trough_balance == pytest.approx(1050.0)

    # 6. Holding duration
    # Durations: [900, 900, 1800, 600, 1200] -> Sum: 5400s -> Mean: 1080s (18 mins)
    assert m.average_holding_duration_seconds == pytest.approx(1080.0)
    assert m.median_holding_duration_seconds == pytest.approx(900.0)


def test_edge_cases_all_wins():
    """Test analyzer behavior when all trades are wins (no losses)."""
    df = pd.DataFrame({
        "id": [1, 2],
        "dateStart": ["2026/05/01 10:00:00", "2026/05/01 11:00:00"],
        "dateEnd": ["2026/05/01 10:10:00", "2026/05/01 11:10:00"],
        "status": ["closed", "closed"],
        "rPnL": [100.0, 200.0],
        "initialBalance": [1000.0, 1000.0],
        "currentRealizedBalance": [1100.0, 1300.0],
    })
    analyzer = PerformanceAnalyzer(trades_input=df)
    m = analyzer.calculate_metrics()

    assert m.winning_trades == 2
    assert m.losing_trades == 0
    assert m.win_rate_pct == 100.0
    assert math.isinf(m.profit_factor)
    assert m.max_drawdown_dollars == 0.0


def test_actual_csv_reconciliation_and_metrics(actual_csv_path):
    """
    Test calculations directly on the actual FX Replay dataset.
    Verifies data integrity, balance math, and exact quantitative outputs.
    """
    assert actual_csv_path.exists(), f"Actual CSV missing at {actual_csv_path}"

    analyzer = PerformanceAnalyzer(trades_input=actual_csv_path)
    m = analyzer.calculate_metrics()

    # Total trades
    assert m.total_trades == 171
    assert m.winning_trades == 32
    assert m.losing_trades == 137
    assert m.breakeven_trades == 2
    assert m.open_trades_excluded == 0
    assert m.duplicate_trades_found == 0

    # Win rate
    assert m.win_rate_pct == pytest.approx(18.7135, rel=1e-3)
    assert m.win_rate_excluding_breakeven_pct == pytest.approx(18.9349, rel=1e-3)

    # Net PnL and Profit Factor
    assert m.total_net_pnl == pytest.approx(19167.28, abs=0.01)
    assert m.gross_profit == pytest.approx(22614.30, abs=0.01)
    assert m.gross_loss == pytest.approx(3447.02, abs=0.01)
    assert m.profit_factor == pytest.approx(6.5605, rel=1e-3)

    # Trade averages
    assert m.average_winning_trade == pytest.approx(706.70, abs=0.01)
    assert m.average_losing_trade == pytest.approx(-25.16, abs=0.01)
    assert m.payoff_ratio == pytest.approx(28.087, rel=1e-2)
    assert m.expectancy_per_trade == pytest.approx(112.089, abs=0.01)

    # Maximum Drawdown
    assert m.max_drawdown_dollars == pytest.approx(971.42, abs=0.01)
    assert m.max_drawdown_pct == pytest.approx(4.4538, rel=1e-3)
    assert m.max_drawdown_peak_balance == pytest.approx(21810.87, abs=0.01)
    assert m.max_drawdown_trough_balance == pytest.approx(20839.45, abs=0.01)

    # Balance reconciliation check: must be exact match down to floating epsilon
    assert m.balance_reconciliation_max_discrepancy < 1e-10

    # Holding duration
    assert m.average_holding_duration_seconds == pytest.approx(1907.72, abs=0.1)  # ~31.8 mins
    assert m.median_holding_duration_seconds == pytest.approx(60.0, abs=1.0)     # 1 min


def test_report_generation(actual_csv_path, tmp_path):
    """Test generating the text performance report."""
    analyzer = PerformanceAnalyzer(trades_input=actual_csv_path)
    report_file = tmp_path / "test_report.txt"
    report_text = analyzer.generate_report(output_path=report_file)

    assert report_file.exists()
    assert "QUANTITATIVE PERFORMANCE ANALYTICS ENGINE" in report_text
    assert "Profit Factor:" in report_text
    assert "6.5605" in report_text
    assert "$19,167.28" in report_text

