"""
Unit tests for Quantitative Risk Management Engine.
File: tests/test_risk_engine.py
"""

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.risk.risk_engine import (
    AccountRiskAnalysis,
    ContractSpecification,
    PositionSizeResult,
    PositionSizingCalculator,
    RiskEngine,
    RiskSimulationResult,
    TradeRiskAnalysis,
    run_risk_pipeline,
)


@pytest.fixture
def actual_csv_path():
    base_dir = Path(__file__).resolve().parent.parent
    return base_dir / "data" / "raw" / "backtesting-analytics (2).csv"


@pytest.fixture
def synthetic_trades_df():
    data = {
        "id": [1, 2, 3, 4, 5],
        "dateStart": [
            "2026/05/01 10:00:00",
            "2026/05/01 10:30:00",
            "2026/05/01 11:00:00",
            "2026/05/01 12:00:00",
            "2026/05/01 13:00:00",
        ],
        "dateEnd": [
            "2026/05/01 10:15:00",
            "2026/05/01 10:45:00",
            "2026/05/01 11:30:00",
            "2026/05/01 12:10:00",
            "2026/05/01 13:20:00",
        ],
        "pair": ["XAUUSD"] * 5,
        "entryPrice": [4600.0, 4600.0, 4600.0, 4600.0, 4600.0],
        "initialSL": [4599.0, 4601.0, 4598.0, 4599.5, 4600.5],
        "amount": [25, 25, 12, 50, 50],
        "rPnL": [250.0, -25.0, -24.0, 100.0, -25.0],
        "status": ["closed"] * 5,
        "initialBalance": [10000.0] * 5,
    }
    return pd.DataFrame(data)


# Test 1: Position Sizing - Fixed Dollar Risk
def test_position_sizing_fixed_dollar():
    calc = PositionSizingCalculator(ContractSpecification(contract_size=1.0, lot_step=1.0))
    res = calc.calculate_fixed_dollar_size(
        account_balance=10000.0,
        risk_dollars=25.0,
        entry_price=4600.0,
        stop_loss=4595.0,  # $5 distance
    )
    assert res.sl_distance_price == 5.0
    assert res.rounded_units == 5.0  # 25 / 5 = 5 units
    assert res.dollar_risk_at_sl == 25.0
    assert res.risk_percentage_of_balance == pytest.approx(0.25)


# Test 2: Position Sizing - Percentage & Dynamic Clamping
def test_position_sizing_percentage_and_dynamic():
    calc = PositionSizingCalculator(ContractSpecification(contract_size=1.0, lot_step=1.0))

    # 1% of 20,000 = $200 risk. Dist = $10 -> 20 units
    res_pct = calc.calculate_percentage_risk_size(
        account_balance=20000.0,
        risk_pct=1.0,
        entry_price=4600.0,
        stop_loss=4590.0,
    )
    assert res_pct.target_risk_dollars == 200.0
    assert res_pct.rounded_units == 20.0

    # Dynamic with maximum dollar clamp of $100
    res_dyn = calc.calculate_dynamic_size(
        account_balance=20000.0,
        risk_pct=1.0,  # would be 200 without clamp
        entry_price=4600.0,
        stop_loss=4590.0,
        max_risk_dollars=100.0,
    )
    assert res_dyn.target_risk_dollars == 100.0
    assert res_dyn.rounded_units == 10.0


# Test 3: Position Sizing - Custom Contract Specification (e.g. 100 oz standard lots)
def test_position_sizing_custom_contract_spec():
    broker_spec = ContractSpecification(
        symbol="XAUUSD",
        contract_size=100.0,  # 100 oz per 1.0 standard lot
        lot_step=0.01,
        min_position_size=0.01,
    )
    calc = PositionSizingCalculator(broker_spec)

    # Risk $500, Entry 2000.0, SL 1995.0 (dist 5.0).
    # Risk per lot = 5.0 * 100 = $500.
    # Lots needed = 500 / 500 = 1.0 lot.
    res = calc.calculate_fixed_dollar_size(
        account_balance=50000.0,
        risk_dollars=500.0,
        entry_price=2000.0,
        stop_loss=1995.0,
    )
    assert res.rounded_units == pytest.approx(1.0, abs=0.01)
    assert res.dollar_risk_at_sl == pytest.approx(500.0)


# Test 4: Position Sizing - Validation of Invalid Inputs
def test_position_sizing_invalid_inputs():
    calc = PositionSizingCalculator()
    with pytest.raises(ValueError, match="Stop loss cannot be equal to entry price"):
        calc.calculate_fixed_dollar_size(10000.0, 25.0, 4600.0, 4600.0)

    with pytest.raises(ValueError, match="Account balance must be positive"):
        calc.calculate_fixed_dollar_size(-500.0, 25.0, 4600.0, 4595.0)

    with pytest.raises(ValueError, match="Risk percentage must be between 0 and 100"):
        calc.calculate_percentage_risk_size(10000.0, -1.0, 4600.0, 4595.0)


# Test 5: Trade Risk Analysis on Synthetic Data
def test_trade_risk_analysis_synthetic(synthetic_trades_df):
    engine = RiskEngine(trades_input=synthetic_trades_df)
    trade_risk = engine.analyze_trade_risk()

    # SL distances: [1.0, 1.0, 2.0, 0.5, 0.5]
    # amounts:      [25,  25,  12,  50,  50]
    # initial risks:[25,  25,  24,  25,  25]
    assert trade_risk.total_trades_analyzed == 5
    assert trade_risk.initial_risk_mean == pytest.approx(24.8)
    assert trade_risk.initial_risk_max == 25.0
    assert trade_risk.initial_risk_min == 24.0
    assert trade_risk.win_trade_risk_mean == 25.0


# Test 6: Account Risk & Streak Analysis
def test_account_risk_streaks_synthetic(synthetic_trades_df):
    engine = RiskEngine(trades_input=synthetic_trades_df)
    acc_risk = engine.analyze_account_risk()

    # rPnL: [250.0, -25.0, -24.0, 100.0, -25.0]
    # signs: [+1, -1, -1, +1, -1]
    # Win streaks: [1, 1], Loss streaks: [2, 1]
    assert acc_risk.max_consecutive_wins == 1
    assert acc_risk.max_consecutive_losses == 2
    assert acc_risk.total_win_streaks == 2
    assert acc_risk.total_loss_streaks == 2


# Test 7: Recovery Factor Calculation
def test_recovery_factor_synthetic(synthetic_trades_df):
    engine = RiskEngine(trades_input=synthetic_trades_df)
    acc_risk = engine.analyze_account_risk()

    # Total net PnL = 250 - 25 - 24 + 100 - 25 = 276.0
    # Equity: 10000 -> 10250 -> 10225 -> 10201 -> 10301 -> 10276
    # Max DD = 10250 - 10201 = 49.0
    assert acc_risk.total_net_pnl == pytest.approx(276.0)
    assert acc_risk.max_drawdown_dollars == pytest.approx(49.0)
    expected_recovery = 276.0 / 49.0
    assert acc_risk.recovery_factor == pytest.approx(expected_recovery, rel=1e-3)


# Test 8: Risk Simulation Compounding Scenarios
def test_risk_simulation_scenarios(synthetic_trades_df):
    engine = RiskEngine(trades_input=synthetic_trades_df)
    sims = engine.simulate_risk_scenarios(scenarios=[0.01, 0.02])

    assert "1.00%" in sims
    assert "2.00%" in sims
    sim_1 = sims["1.00%"]
    sim_2 = sims["2.00%"]
    assert sim_1.initial_balance == 10000.0
    assert sim_2.initial_balance == 10000.0
    assert len(sim_1.equity_curve) == 6  # initial + 5 trades
    # 2% compounding should amplify returns and drawdowns relative to 1%
    assert abs(sim_2.max_drawdown_dollars) >= abs(sim_1.max_drawdown_dollars)


# Test 9: Execution and Audit Against Actual FX Replay CSV
def test_actual_csv_risk_engine(actual_csv_path):
    assert actual_csv_path.exists()
    engine = RiskEngine(trades_input=actual_csv_path)

    trade_risk = engine.analyze_trade_risk()
    acc_risk = engine.analyze_account_risk()
    sims = engine.simulate_risk_scenarios()

    # Trade risk validation
    assert trade_risk.total_trades_analyzed == 171
    assert trade_risk.initial_risk_mean == pytest.approx(25.21, abs=0.05)
    assert trade_risk.initial_risk_median == pytest.approx(25.02, abs=0.05)
    assert trade_risk.largest_risk_dollars == pytest.approx(62.69, abs=0.05)
    assert trade_risk.largest_realized_loss_dollars == pytest.approx(-44.55, abs=0.05)
    assert trade_risk.win_trade_risk_mean == pytest.approx(25.00, abs=0.05)
    assert trade_risk.loss_trade_risk_mean == pytest.approx(25.26, abs=0.05)

    # Account risk validation
    assert acc_risk.max_drawdown_dollars == pytest.approx(971.42, abs=0.05)
    assert acc_risk.max_drawdown_pct == pytest.approx(4.45, abs=0.05)
    assert acc_risk.max_consecutive_losses == 35
    assert acc_risk.max_consecutive_wins == 6
    assert acc_risk.recovery_factor == pytest.approx(19.73, rel=1e-2)
    assert acc_risk.risk_of_ruin_theoretical_pct < 1e-4

    # Simulations present
    assert "0.25%" in sims
    assert "1.00%" in sims
    assert "2.00%" in sims


# Test 10: Risk Management Report Generation
def test_report_generation(actual_csv_path, tmp_path):
    engine = RiskEngine(trades_input=actual_csv_path)
    rep_file = tmp_path / "risk_rep.txt"
    rep_text = engine.generate_risk_report(output_path=rep_file)

    assert rep_file.exists()
    assert "QUANTITATIVE RISK MANAGEMENT ENGINE" in rep_text
    assert "Maximum Consecutive Losses:       35 trades" in rep_text
    assert "Recovery Factor:                  19.73" in rep_text
    assert "SECTION A: TRADE RISK ANALYSIS" in rep_text
    assert "SECTION D: RISK SIMULATION" in rep_text

