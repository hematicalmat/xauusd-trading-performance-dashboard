"""
Unit tests for Monte Carlo Simulation Engine.
File: tests/test_monte_carlo.py
"""

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.simulation.monte_carlo import (
    MonteCarloConfig,
    MonteCarloSimulator,
    SimulationSummary,
    run_monte_carlo_pipeline,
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
        "rPnL": [100.0, -25.0, -24.0, 50.0, -25.0],
        "status": ["closed"] * 5,
        "initialBalance": [10000.0] * 5,
    }
    return pd.DataFrame(data)


# Test 1: Seed Reproducibility
def test_monte_carlo_seed_reproducibility(synthetic_trades_df):
    cfg1 = MonteCarloConfig(n_simulations=500, random_seed=42)
    cfg2 = MonteCarloConfig(n_simulations=500, random_seed=42)

    sim1 = MonteCarloSimulator(synthetic_trades_df, cfg1).run_fixed_dollar_bootstrap()
    sim2 = MonteCarloSimulator(synthetic_trades_df, cfg2).run_fixed_dollar_bootstrap()

    np.testing.assert_allclose(sim1.final_equity_array, sim2.final_equity_array)
    assert sim1.final_equity_median == sim2.final_equity_median
    assert sim1.max_drawdown_pct_median == sim2.max_drawdown_pct_median


# Test 2: Different Seeds Produce Different Sequences
def test_different_seeds_produce_different_paths(synthetic_trades_df):
    cfg1 = MonteCarloConfig(n_simulations=500, random_seed=42)
    cfg2 = MonteCarloConfig(n_simulations=500, random_seed=999)

    sim1 = MonteCarloSimulator(synthetic_trades_df, cfg1).run_fixed_dollar_bootstrap()
    sim2 = MonteCarloSimulator(synthetic_trades_df, cfg2).run_fixed_dollar_bootstrap()

    assert not np.array_equal(sim1.final_equity_array, sim2.final_equity_array)


# Test 3: Bootstrap Resampling With Replacement
def test_bootstrap_sampling_with_replacement(synthetic_trades_df):
    sim = MonteCarloSimulator(synthetic_trades_df)
    # Generate 1 path of 20 trades from 5 trade pool
    indices = sim._generate_resample_indices(n_sims=1, n_trades=20, seed=42)[0]
    assert len(indices) == 20
    # Sampling with replacement must contain duplicate trades
    assert len(set(indices)) <= 5
    assert len(set(indices)) < len(indices)


# Test 4: Fixed-Dollar Simulation Mathematical Exactness
def test_fixed_dollar_simulation_math(synthetic_trades_df):
    cfg = MonteCarloConfig(n_simulations=100, initial_balance=5000.0, random_seed=42)
    sim = MonteCarloSimulator(synthetic_trades_df, cfg)
    res = sim.run_fixed_dollar_bootstrap(trades_per_path=5)

    assert res.n_simulations == 100
    assert res.trades_per_path == 5
    assert len(res.final_equity_array) == 100
    assert res.model_type == "fixed_dollar"
    # Starting balance is 5000
    assert res.sample_paths.shape[1] == 6  # step 0 to 5
    assert (res.sample_paths[:, 0] == 5000.0).all()


# Test 5: Proportional Compounding Formula Verification
def test_proportional_compounding_math():
    # Construct 1 trade with R = +2.0
    df = pd.DataFrame({
        "id": [1],
        "dateStart": ["2026/05/01 10:00:00"],
        "dateEnd": ["2026/05/01 10:10:00"],
        "entryPrice": [100.0],
        "initialSL": [90.0],  # dist = 10
        "amount": [1.0],      # planned risk = 10.0
        "rPnL": [20.0],       # R = +2.0
        "status": ["closed"],
    })
    cfg = MonteCarloConfig(n_simulations=10, initial_balance=1000.0, random_seed=42)
    sim = MonteCarloSimulator(df, cfg)
    # Risk 10% (0.10). 1 trade: 1000 * (1 + 0.10 * 2.0) = 1000 * 1.20 = 1200.0
    res = sim.run_proportional_bootstrap(risk_fraction=0.10, trades_per_path=1)

    assert np.allclose(res.final_equity_array, 1200.0)


# Test 6: Drawdown Exceedance Monotonicity
def test_drawdown_exceedance_probabilities(synthetic_trades_df):
    sim = MonteCarloSimulator(synthetic_trades_df)
    res = sim.run_fixed_dollar_bootstrap(n_simulations=1000, seed=42)

    p10 = res.prob_drawdown_exceeding[10.0]
    p20 = res.prob_drawdown_exceeding[20.0]
    p30 = res.prob_drawdown_exceeding[30.0]
    p50 = res.prob_drawdown_exceeding[50.0]

    # Probabilities must be monotonically decreasing as threshold increases
    assert 100.0 >= p10 >= p20 >= p30 >= p50 >= 0.0


# Test 7: Confidence Intervals Monotonic Ordering
def test_percentiles_monotonicity(synthetic_trades_df):
    sim = MonteCarloSimulator(synthetic_trades_df)
    res = sim.run_fixed_dollar_bootstrap(n_simulations=1000, seed=42)

    pcts = res.final_equity_percentiles
    assert pcts[1.0] <= pcts[5.0] <= pcts[25.0] <= pcts[50.0] <= pcts[75.0] <= pcts[95.0] <= pcts[99.0]
    assert res.final_equity_5th_pct <= res.final_equity_median <= res.final_equity_95th_pct


# Test 8: Proportional Risk Sizing Scenarios Comparison
def test_proportional_scenarios_comparison(synthetic_trades_df):
    sim = MonteCarloSimulator(synthetic_trades_df)
    scenarios = sim.run_all_scenarios()

    assert "Fixed Dollar (~$25)" in scenarios
    assert "0.25% Compounding" in scenarios
    assert "0.50% Compounding" in scenarios
    assert "1.00% Compounding" in scenarios
    assert "2.00% Compounding" in scenarios

    # Higher proportional risk must increase median drawdown
    dd_025 = scenarios["0.25% Compounding"].max_drawdown_pct_median
    dd_100 = scenarios["1.00% Compounding"].max_drawdown_pct_median
    dd_200 = scenarios["2.00% Compounding"].max_drawdown_pct_median
    assert dd_025 < dd_100 < dd_200


# Test 9: Execution on Actual FX Replay Dataset with 10,000 Paths
def test_actual_csv_monte_carlo_10k_paths(actual_csv_path):
    assert actual_csv_path.exists()
    cfg = MonteCarloConfig(n_simulations=10000, random_seed=42)
    sim = MonteCarloSimulator(actual_csv_path, cfg)
    fixed = sim.run_fixed_dollar_bootstrap()

    # 1. 100% of paths are profitable under fixed dollar sizing
    assert fixed.probability_profitable_pct == 100.0
    assert fixed.probability_loss_pct == 0.0

    # 2. Terminal equity values
    assert fixed.final_equity_median == pytest.approx(28918.69, abs=250.0)
    assert fixed.final_equity_5th_pct == pytest.approx(21434.50, abs=350.0)
    assert fixed.final_equity_95th_pct == pytest.approx(37285.42, abs=450.0)

    # 3. Maximum drawdown
    assert fixed.max_drawdown_pct_median == pytest.approx(2.96, abs=0.25)
    assert fixed.max_drawdown_pct_95th_pct == pytest.approx(5.78, abs=0.35)

    # 4. Drawdown exceedance probabilities for fixed dollar
    assert fixed.prob_drawdown_exceeding[10.0] < 1.0  # ~0.18%
    assert fixed.prob_drawdown_exceeding[20.0] == 0.0
    assert fixed.prob_drawdown_exceeding[50.0] == 0.0


# Test 10: Visualization and Report File Generation
def test_visualizations_and_report_generation(actual_csv_path, tmp_path):
    cfg = MonteCarloConfig(n_simulations=500, random_seed=42)
    sim = MonteCarloSimulator(actual_csv_path, cfg)

    # Generate charts
    paths_file, dist_file = sim.generate_visualizations(output_dir=tmp_path)
    assert paths_file.exists()
    assert dist_file.exists()
    assert paths_file.stat().st_size > 1000
    assert dist_file.stat().st_size > 1000

    # Generate report
    rep_file = tmp_path / "test_mc_report.txt"
    rep_text = sim.generate_report(output_path=rep_file)
    assert rep_file.exists()
    assert "STAGE 4 — MONTE CARLO SIMULATION" in rep_text
    assert "EXECUTIVE SUMMARY" in rep_text
    assert "PROPORTIONAL COMPOUNDING" in rep_text
