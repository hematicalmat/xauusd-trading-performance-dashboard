"""
Unit tests for Market Regime Analysis Engine.
File: tests/test_regime.py
"""

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.regime.regime_classifier import (
    MarketRegimeClassifier,
    OHLCDataStatus,
    RegimeAnalysisResult,
    calculate_adx,
    calculate_atr,
    calculate_ema,
    classify_market_regimes,
    load_ohlc_data,
    match_trades_to_regime,
)


@pytest.fixture
def synthetic_ohlc_df():
    """Generates synthetic 1-minute OHLC series with distinct trend phases."""
    timestamps = pd.date_range("2026-05-01 12:00:00", periods=100, freq="1min")
    prices = 4600.0 + np.cumsum(np.linspace(0.1, 0.5, 100))  # steady uptrend
    highs = prices + 0.5
    lows = prices - 0.5
    opens = prices - 0.2
    closes = prices + 0.3

    return pd.DataFrame({
        "timestamp": timestamps,
        "open": opens,
        "high": highs,
        "low": lows,
        "close": closes,
        "volume": np.random.randint(100, 1000, 100),
    })


@pytest.fixture
def synthetic_trades():
    return pd.DataFrame({
        "id": [1, 2],
        "dateStart": ["2026-05-01 12:30:00", "2026-05-01 12:45:00"],
        "rPnL": [100.0, -25.0],
    })


# Test 1: OHLC Importer Graceful Pending Status When No File
def test_ohlc_importer_pending_when_no_data():
    df, meta = load_ohlc_data("non_existent_file.csv")
    assert df is None
    assert meta["status"] == OHLCDataStatus.PENDING_OHLC_DATA
    assert meta["is_available"] is False
    assert "not found" in meta["message"].lower()


# Test 2: Schema Validation on Invalid DataFrame
def test_ohlc_importer_schema_validation():
    invalid_df = pd.DataFrame({"timestamp": ["2026-05-01 10:00:00"], "open": [100.0]})  # missing high, low, close
    df, meta = load_ohlc_data(invalid_df)
    assert df is None
    assert meta["status"] == OHLCDataStatus.INVALID_SCHEMA
    assert "missing required columns" in meta["message"].lower()


# Test 3: Technical Indicators - EMA Calculation
def test_calculate_ema_math():
    series = pd.Series([10.0, 12.0, 14.0, 16.0, 18.0, 20.0])
    ema = calculate_ema(series, period=3)
    assert len(ema) == len(series)
    assert ema.iloc[-1] > ema.iloc[0]
    # Check EMA is closer to recent values than simple mean
    assert ema.iloc[-1] > series.mean()


# Test 4: Technical Indicators - ATR Calculation
def test_calculate_atr_math():
    high = pd.Series([105.0, 106.0, 107.0, 108.0])
    low = pd.Series([95.0, 96.0, 97.0, 98.0])
    close = pd.Series([100.0, 101.0, 102.0, 103.0])
    atr = calculate_atr(high, low, close, period=2)
    assert len(atr) == 4
    assert (atr > 0).all()
    # High - Low is 10.0, so ATR should be around 10.0
    assert atr.iloc[-1] == pytest.approx(10.0, abs=0.5)


# Test 5: Technical Indicators - ADX Bounds and Sensitivity
def test_calculate_adx_math(synthetic_ohlc_df):
    adx, plus_di, minus_di = calculate_adx(
        synthetic_ohlc_df["high"],
        synthetic_ohlc_df["low"],
        synthetic_ohlc_df["close"],
        period=14,
    )
    assert (adx >= 0.0).all() and (adx <= 100.0).all()
    assert (plus_di >= 0.0).all() and (plus_di <= 100.0).all()
    assert (minus_di >= 0.0).all() and (minus_di <= 100.0).all()
    # In a strong uptrend, +DI must dominate -DI
    assert plus_di.iloc[-1] > minus_di.iloc[-1]


# Test 6: Regime Classification Identifies Trending Up
def test_classify_market_regimes_uptrend(synthetic_ohlc_df):
    classified = classify_market_regimes(synthetic_ohlc_df, adx_threshold=20.0)
    assert "regime" in classified.columns
    assert "volatility_regime" in classified.columns
    # Latter part of steady uptrend must be classified as TRENDING_UP
    late_regimes = classified["regime"].iloc[50:].unique()
    assert "TRENDING_UP" in late_regimes


# Test 7: Strict Look-Ahead Bias Prevention in Trade Matching
def test_look_ahead_bias_prevention(synthetic_ohlc_df, synthetic_trades):
    # Prepare OHLC with candle_close_time
    synthetic_ohlc_df["candle_close_time"] = synthetic_ohlc_df["timestamp"] + pd.to_timedelta("1min")
    classified = classify_market_regimes(synthetic_ohlc_df)

    matched = match_trades_to_regime(synthetic_trades, classified)
    assert "candle_close_time" in matched.columns
    assert "regime" in matched.columns

    # Invariant: candle_close_time <= dateStart
    for _, row in matched.iterrows():
        trade_entry = pd.to_datetime(row["dateStart"])
        candle_closed = pd.to_datetime(row["candle_close_time"])
        assert candle_closed <= trade_entry, f"Look-ahead violation: {candle_closed} > {trade_entry}"


# Test 8: End-to-End MarketRegimeClassifier
def test_market_regime_classifier_pending_state(synthetic_trades):
    # When no OHLC is passed and no default file exists
    classifier = MarketRegimeClassifier(ohlc_source="non_existent_ohlc.csv")
    assert not classifier.is_available
    res = classifier.analyze_trades_by_regime(synthetic_trades)
    assert res.status == OHLCDataStatus.PENDING_OHLC_DATA
    assert not res.is_available
    assert res.regime_performance is None
    assert "PENDING_OHLC_DATA" in res.message


# Test 9: End-to-End MarketRegimeClassifier With Valid OHLC Data
def test_market_regime_classifier_active_state(synthetic_ohlc_df, synthetic_trades):
    # Pass valid DataFrame
    classifier = MarketRegimeClassifier(ohlc_source=synthetic_ohlc_df, adx_threshold=20.0)
    assert classifier.is_available
    res = classifier.analyze_trades_by_regime(synthetic_trades)
    assert res.status == OHLCDataStatus.AVAILABLE
    assert res.is_available
    assert res.regime_performance is not None
    assert len(res.regime_performance) > 0

