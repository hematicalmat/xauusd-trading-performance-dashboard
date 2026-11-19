"""
Market Regime Analysis Engine for Quantitative Trading Research & Risk Management System.
Module: src/regime/regime_classifier.py

Implements XAUUSD OHLC ingestion, ADX, EMA 20/50, and ATR technical indicators,
strict look-ahead-free trade-to-candle matching, and robust regime classification.
When genuine OHLC data is unavailable, cleanly marks empirical regime results as pending.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

# Ensure project root is in sys.path
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))


class OHLCDataStatus(str, Enum):
    """Status indicator for OHLC market data availability."""

    AVAILABLE = "AVAILABLE"
    PENDING_OHLC_DATA = "PENDING_OHLC_DATA"
    INVALID_SCHEMA = "INVALID_SCHEMA"


@dataclass
class RegimeAnalysisResult:
    """Encapsulates market regime analysis and trade matching outputs."""

    status: OHLCDataStatus
    is_available: bool
    message: str
    ohlc_records_count: int = 0
    matched_trades_count: int = 0
    regime_breakdown: Dict[str, Any] = field(default_factory=dict)
    regime_performance: Optional[pd.DataFrame] = None
    classified_ohlc: Optional[pd.DataFrame] = None


def calculate_ema(series: pd.Series, period: int) -> pd.Series:
    """Calculate Exponential Moving Average (EMA)."""
    return series.ewm(span=period, adjust=False).mean()


def calculate_atr(
    high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14
) -> pd.Series:
    """
    Calculate Average True Range (ATR) using Wilder's smoothing.

    TR = max(High - Low, |High - Close_prev|, |Low - Close_prev|)
    """
    prev_close = close.shift(1)
    tr1 = high - low
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()
    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    # Wilder's smoothing: ewm with alpha = 1 / period
    atr = true_range.ewm(alpha=1.0 / period, adjust=False).mean()
    return atr


def calculate_adx(
    high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate Average Directional Index (ADX), +DI, and -DI using Wilder's smoothing.

    Returns
    -------
    Tuple[pd.Series, pd.Series, pd.Series]
        (adx, plus_di, minus_di)
    """
    up_move = high - high.shift(1)
    down_move = low.shift(1) - low

    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)

    plus_dm_series = pd.Series(plus_dm, index=high.index)
    minus_dm_series = pd.Series(minus_dm, index=low.index)

    # True range
    prev_close = close.shift(1)
    tr1 = high - low
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()
    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    # Wilder smoothing (alpha = 1 / period)
    smoothed_tr = true_range.ewm(alpha=1.0 / period, adjust=False).mean()
    smoothed_plus_dm = plus_dm_series.ewm(alpha=1.0 / period, adjust=False).mean()
    smoothed_minus_dm = minus_dm_series.ewm(alpha=1.0 / period, adjust=False).mean()

    # Prevent division by zero
    safe_tr = smoothed_tr.replace(0, np.nan)
    plus_di = 100.0 * (smoothed_plus_dm / safe_tr)
    minus_di = 100.0 * (smoothed_minus_dm / safe_tr)

    di_sum = plus_di + minus_di
    di_diff = (plus_di - minus_di).abs()

    safe_di_sum = di_sum.replace(0, np.nan)
    dx = 100.0 * (di_diff / safe_di_sum)
    adx = dx.ewm(alpha=1.0 / period, adjust=False).mean()

    return adx.fillna(0.0), plus_di.fillna(0.0), minus_di.fillna(0.0)


def load_ohlc_data(
    source: Optional[Union[str, Path, pd.DataFrame]] = None,
    timeframe: str = "1m",
) -> Tuple[Optional[pd.DataFrame], Dict[str, Any]]:
    """
    Ingest and normalize XAUUSD OHLC price candle data.

    Parameters
    ----------
    source : Optional[Union[str, Path, pd.DataFrame]]
        File path to OHLC CSV or pre-loaded DataFrame.
    timeframe : str, default '1m'
        Candle resolution ('1m', '5m', '15m', '1h', etc.).

    Returns
    -------
    Tuple[Optional[pd.DataFrame], Dict[str, Any]]
        Cleaned OHLC DataFrame and metadata dictionary detailing status.
    """
    if source is None:
        # Check standard data locations
        candidate_paths = [
            _PROJECT_ROOT / "data" / "raw" / "xauusd_ohlc.csv",
            _PROJECT_ROOT / "data" / "raw" / "xauusd_1m.csv",
            _PROJECT_ROOT / "data" / "processed" / "xauusd_ohlc.parquet",
        ]
        found_path = None
        for p in candidate_paths:
            if p.exists():
                found_path = p
                break
        if found_path is None:
            return None, {
                "status": OHLCDataStatus.PENDING_OHLC_DATA,
                "is_available": False,
                "message": (
                    "No genuine XAUUSD OHLC candle file found in data/. "
                    "Empirical regime matching marked as PENDING_OHLC_DATA to prevent fabrication."
                ),
            }
        source = found_path

    if isinstance(source, (str, Path)):
        p = Path(source).resolve()
        if not p.exists():
            return None, {
                "status": OHLCDataStatus.PENDING_OHLC_DATA,
                "is_available": False,
                "message": f"OHLC file not found at {p}.",
            }
        if p.suffix == ".parquet":
            df = pd.read_parquet(p)
        else:
            df = pd.read_csv(p)
    elif isinstance(source, pd.DataFrame):
        df = source.copy()
    else:
        return None, {
            "status": OHLCDataStatus.INVALID_SCHEMA,
            "is_available": False,
            "message": f"Unsupported source type: {type(source)}",
        }

    # Normalize column names
    col_mapping = {}
    for col in df.columns:
        c_lower = str(col).strip().lower()
        if c_lower in ["time", "timestamp", "date", "datetime", "datestart"]:
            col_mapping[col] = "timestamp"
        elif c_lower in ["open", "o"]:
            col_mapping[col] = "open"
        elif c_lower in ["high", "h"]:
            col_mapping[col] = "high"
        elif c_lower in ["low", "l"]:
            col_mapping[col] = "low"
        elif c_lower in ["close", "c"]:
            col_mapping[col] = "close"
        elif c_lower in ["volume", "vol", "v"]:
            col_mapping[col] = "volume"

    df = df.rename(columns=col_mapping)

    required_cols = ["timestamp", "open", "high", "low", "close"]
    missing_cols = [c for c in required_cols if c not in df.columns]
    if missing_cols:
        return None, {
            "status": OHLCDataStatus.INVALID_SCHEMA,
            "is_available": False,
            "message": f"OHLC data missing required columns: {missing_cols}",
        }

    # Parse timestamps
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp", "open", "high", "low", "close"])
    df = df.sort_values(by="timestamp").reset_index(drop=True)

    # Cast numeric prices
    for c in ["open", "high", "low", "close"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # Add candle close time to strictly prevent look-ahead bias
    td = pd.to_timedelta(timeframe)
    df["candle_close_time"] = df["timestamp"] + td

    metadata = {
        "status": OHLCDataStatus.AVAILABLE,
        "is_available": True,
        "record_count": len(df),
        "start_time": df["timestamp"].min(),
        "end_time": df["timestamp"].max(),
        "timeframe": timeframe,
    }
    return df, metadata


def classify_market_regimes(
    ohlc_df: pd.DataFrame,
    adx_threshold: float = 25.0,
    ema_fast: int = 20,
    ema_slow: int = 50,
    atr_period: int = 14,
) -> pd.DataFrame:
    """
    Compute indicators and classify candles into trend and volatility regimes.

    Regimes:
    - TRENDING_UP: EMA20 > EMA50, Close > EMA20, +DI > -DI, and ADX >= 25
    - TRENDING_DOWN: EMA20 < EMA50, Close < EMA20, -DI > +DI, and ADX >= 25
    - SIDEWAYS / RANGING: ADX < 25 or moving averages lack alignment
    """
    df = ohlc_df.copy()

    # 1. Technical Indicators
    df[f"ema_{ema_fast}"] = calculate_ema(df["close"], ema_fast)
    df[f"ema_{ema_slow}"] = calculate_ema(df["close"], ema_slow)
    df[f"atr_{atr_period}"] = calculate_atr(df["high"], df["low"], df["close"], atr_period)

    adx, plus_di, minus_di = calculate_adx(df["high"], df["low"], df["close"], atr_period)
    df["adx"] = adx
    df["plus_di"] = plus_di
    df["minus_di"] = minus_di

    # Volatility regime
    rolling_atr_mean = df[f"atr_{atr_period}"].rolling(window=50, min_periods=10).mean()
    df["volatility_regime"] = np.where(
        df[f"atr_{atr_period}"] >= rolling_atr_mean, "HIGH_VOLATILITY", "LOW_VOLATILITY"
    )

    # 2. Regime Classification
    fast_ema = df[f"ema_{ema_fast}"]
    slow_ema = df[f"ema_{ema_slow}"]
    close = df["close"]

    uptrend_cond = (fast_ema > slow_ema) & (close > fast_ema) & (df["plus_di"] > df["minus_di"]) & (df["adx"] >= adx_threshold)
    downtrend_cond = (fast_ema < slow_ema) & (close < fast_ema) & (df["minus_di"] > df["plus_di"]) & (df["adx"] >= adx_threshold)

    conditions = [uptrend_cond, downtrend_cond]
    choices = ["TRENDING_UP", "TRENDING_DOWN"]

    df["regime"] = np.select(conditions, choices, default="SIDEWAYS / RANGING")
    return df


def match_trades_to_regime(
    trades_df: pd.DataFrame,
    classified_ohlc: pd.DataFrame,
) -> pd.DataFrame:
    """
    Match trade entry timestamps to the latest completed market regime candle.

    LOOK-AHEAD BIAS PREVENTION:
    Uses `merge_asof` on `candle_close_time <= dateStart` with `direction='backward'`.
    Guarantees that a trade entered at time t is classified exclusively by candles
    that completed and closed at or before t.
    """
    trades = trades_df.copy()
    ohlc = classified_ohlc.copy()

    if "dateStart" not in trades.columns:
        raise KeyError("Trades DataFrame must have 'dateStart' column.")

    trades["dateStart"] = pd.to_datetime(trades["dateStart"], errors="coerce")
    ohlc["candle_close_time"] = pd.to_datetime(ohlc["candle_close_time"], errors="coerce")

    # Sort both chronologically for merge_asof
    trades = trades.sort_values(by="dateStart").reset_index(drop=True)
    ohlc = ohlc.sort_values(by="candle_close_time").reset_index(drop=True)

    # Merge asof: match latest candle whose candle_close_time <= trade.dateStart
    matched = pd.merge_asof(
        trades,
        ohlc[["candle_close_time", "regime", "volatility_regime", "adx", "plus_di", "minus_di"]],
        left_on="dateStart",
        right_on="candle_close_time",
        direction="backward",
    )

    # Verify look-ahead bias invariant: candle_close_time <= dateStart
    valid_matches = matched["candle_close_time"].notna()
    if valid_matches.any():
        look_ahead_violations = (
            matched.loc[valid_matches, "candle_close_time"]
            > matched.loc[valid_matches, "dateStart"]
        ).sum()
        if look_ahead_violations > 0:
            raise ValueError(
                f"Look-ahead bias detected! {look_ahead_violations} trades matched to unclosed future candles."
            )

    return matched


class MarketRegimeClassifier:
    """
    Orchestrator for Market Regime Analysis.
    Safely handles both available and pending OHLC market feeds without fabricating data.
    """

    def __init__(
        self,
        ohlc_source: Optional[Union[str, Path, pd.DataFrame]] = None,
        adx_threshold: float = 25.0,
    ) -> None:
        self.adx_threshold = adx_threshold
        self.ohlc_df, self.metadata = load_ohlc_data(ohlc_source)
        self.classified_ohlc: Optional[pd.DataFrame] = None
        if self.ohlc_df is not None:
            self.classified_ohlc = classify_market_regimes(
                self.ohlc_df, adx_threshold=self.adx_threshold
            )

    @property
    def is_available(self) -> bool:
        """Return True if genuine OHLC data is loaded and available."""
        return self.metadata.get("is_available", False)

    def analyze_trades_by_regime(
        self, trades_df: pd.DataFrame
    ) -> RegimeAnalysisResult:
        """
        Segment trade performance by market regime if OHLC data is available;
        otherwise return structured PENDING_OHLC_DATA result without fabrication.
        """
        if not self.is_available or self.classified_ohlc is None:
            return RegimeAnalysisResult(
                status=OHLCDataStatus.PENDING_OHLC_DATA,
                is_available=False,
                message=(
                    "Genuine XAUUSD OHLC candle feed is currently unavailable. "
                    "Empirical regime classification marked as PENDING_OHLC_DATA. "
                    "To activate, provide genuine OHLC CSV with [timestamp, open, high, low, close]."
                ),
            )

        matched_trades = match_trades_to_regime(trades_df, self.classified_ohlc)

        # Performance breakdown by regime
        records = []
        for regime_name, group in matched_trades.groupby("regime"):
            n_trades = len(group)
            wins = (group["rPnL"] > 0).sum()
            losses = (group["rPnL"] < 0).sum()
            win_rate = (wins / n_trades * 100.0) if n_trades > 0 else 0.0
            net_pnl = group["rPnL"].sum()
            gross_profit = group.loc[group["rPnL"] > 0, "rPnL"].sum()
            gross_loss = abs(group.loc[group["rPnL"] < 0, "rPnL"].sum())
            profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else (float("inf") if gross_profit > 0 else 0.0)

            records.append({
                "regime": regime_name,
                "trades": n_trades,
                "wins": int(wins),
                "losses": int(losses),
                "win_rate_pct": float(win_rate),
                "net_pnl": float(net_pnl),
                "gross_profit": float(gross_profit),
                "gross_loss": float(gross_loss),
                "profit_factor": float(profit_factor),
                "avg_trade_pnl": float(group["rPnL"].mean()),
            })

        perf_df = pd.DataFrame(records)
        regime_dist = (
            self.classified_ohlc["regime"].value_counts(normalize=True) * 100.0
        ).to_dict()

        return RegimeAnalysisResult(
            status=OHLCDataStatus.AVAILABLE,
            is_available=True,
            message="Empirical market regime analysis successfully completed.",
            ohlc_records_count=len(self.classified_ohlc),
            matched_trades_count=len(matched_trades),
            regime_breakdown=regime_dist,
            regime_performance=perf_df,
            classified_ohlc=self.classified_ohlc,
        )

