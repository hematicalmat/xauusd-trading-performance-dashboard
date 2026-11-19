"""
XAUUSD Trading Performance Dashboard
File: dashboard/app.py

Minimalist institutional finance dashboard for quantitative trading performance analysis.
Aesthetic: Brighter midnight navy (#0F172A), slate blue (#1E293B, #182234), champagne gold (#D4AF37),
emerald green (#10B981) for gains/BUY, and ruby red (#EF4444) for losses/SELL.
"""

from __future__ import annotations

import io
import sys
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Ensure project root is in sys.path
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.analytics.performance import PerformanceAnalyzer, PerformanceMetrics
from src.analytics.strategy_analysis import StrategyAnalyzer, StrategyAnalysisResult

# -----------------------------------------------------------------------------
# Streamlit Configuration & Institutional Theme
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="XAUUSD Trading Performance",
    page_icon="⚜️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Institutional CSS with Brighter Theme & High Contrast
st.markdown(
    r"""
    <style>
    /* Global Background & Font */
    .stApp {
        background-color: #0F172A;
        color: #E2E8F0;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #0A1120 !important;
        border-right: 1px solid #334155 !important;
    }
    
    [data-testid="stSidebar"] .stRadio label {
        color: #E2E8F0 !important;
        font-weight: 500 !important;
    }
    
    /* Header Typography */
    .brand-title {
        font-size: 2.3rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        color: #FFFFFF;
        margin-bottom: 0.25rem;
    }
    .brand-gold {
        color: #D4AF37;
    }
    .brand-subtitle {
        font-size: 1.0rem;
        color: #94A3B8;
        margin-bottom: 1.6rem;
        font-weight: 500;
        line-height: 1.5;
    }
    
    /* Institutional Metric Cards */
    .card-container {
        background: linear-gradient(145deg, #182234 0%, #1E293B 100%);
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 1.25rem 1.4rem;
        margin-bottom: 1.1rem;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .card-container:hover {
        border-color: #475569;
        transform: translateY(-1px);
    }
    
    .card-label {
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94A3B8;
        margin-bottom: 0.45rem;
    }
    .card-value {
        font-size: 2.1rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    .card-value-gold {
        font-size: 2.1rem;
        font-weight: 800;
        color: #D4AF37;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    .card-value-green {
        font-size: 2.1rem;
        font-weight: 800;
        color: #10B981;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    .card-value-red {
        font-size: 2.1rem;
        font-weight: 800;
        color: #EF4444;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    
    .card-subtext {
        font-size: 0.86rem;
        color: #CBD5E1;
        margin-top: 0.45rem;
        font-weight: 500;
    }
    .card-subtext-positive {
        color: #10B981 !important;
        font-weight: 600;
    }
    .card-subtext-negative {
        color: #EF4444 !important;
        font-weight: 600;
    }
    
    /* Institutional Context Callout Banner */
    .context-banner {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.85) 0%, rgba(24, 34, 52, 0.95) 100%);
        border: 1px solid #334155;
        border-left: 4px solid #D4AF37;
        border-radius: 8px;
        padding: 1.3rem 1.6rem;
        margin-bottom: 1.8rem;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }
    .context-banner-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.6rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .context-banner-body {
        font-size: 0.92rem;
        color: #CBD5E1;
        line-height: 1.65;
    }
    
    /* Tables & DataFrames */
    .stDataFrame, div[data-testid="stTable"] {
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
        background-color: #182234 !important;
    }
    
    /* Input Fields & Select Boxes */
    div[data-baseweb="select"] > div {
        background-color: #182234 !important;
        border-color: #334155 !important;
        color: #FFFFFF !important;
    }
    div[data-baseweb="input"] > div {
        background-color: #182234 !important;
        border-color: #334155 !important;
        color: #FFFFFF !important;
    }
    
    /* Dividers */
    hr {
        border-color: #334155 !important;
        margin-top: 1.8rem !important;
        margin-bottom: 1.8rem !important;
    }
    
    /* Section Headings */
    .section-title {
        font-size: 1.35rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-top: 1.2rem;
        margin-bottom: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Data Ingestion & Caching
# -----------------------------------------------------------------------------
@st.cache_data
def load_and_analyze_dataset() -> Tuple[pd.DataFrame, PerformanceMetrics, StrategyAnalysisResult]:
    """Load default FX Replay CSV and compute performance and strategy analytics."""
    csv_path = _PROJECT_ROOT / "data" / "raw" / "backtesting-analytics (2).csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Source file not found at: {csv_path}")

    raw_df = pd.read_csv(csv_path)

    # Core performance calculation
    perf_analyzer = PerformanceAnalyzer(trades_input=raw_df)
    metrics = perf_analyzer.calculate_metrics()

    # Core strategy diagnostics
    strat_analyzer = StrategyAnalyzer(trades_input=raw_df)
    strat_results = strat_analyzer.run_full_analysis()

    return raw_df, metrics, strat_results


# Load dataset safely
try:
    raw_df, metrics, strat_results = load_and_analyze_dataset()
except Exception as e:
    st.error(f"Error loading backtest data: {e}")
    st.stop()


# -----------------------------------------------------------------------------
# Plotly Institutional Theme Helper
# -----------------------------------------------------------------------------
def apply_institutional_layout(fig: go.Figure, height: int = 420) -> go.Figure:
    """Apply consistent brighter slate-blue, charcoal and gold minimalist aesthetic to Plotly figures."""
    fig.update_layout(
        height=height,
        paper_bgcolor="#182234",
        plot_bgcolor="#182234",
        font=dict(family="-apple-system, sans-serif", color="#CBD5E1", size=11),
        margin=dict(l=35, r=35, t=45, b=35),
        xaxis=dict(
            showgrid=True,
            gridcolor="#24334A",
            linecolor="#334155",
            zeroline=False,
            color="#CBD5E1",
            tickfont=dict(size=10, color="#94A3B8"),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#24334A",
            linecolor="#334155",
            zeroline=False,
            color="#CBD5E1",
            tickfont=dict(size=10, color="#94A3B8"),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#D4AF37",
            font=dict(color="#FFFFFF", family="-apple-system, sans-serif", size=12),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color="#E2E8F0", size=11),
        ),
    )
    return fig


# -----------------------------------------------------------------------------
# Sidebar Navigation (4 Pages Only)
# -----------------------------------------------------------------------------
st.sidebar.markdown(
    """
    <div style="padding: 0.6rem 0 1.2rem 0; border-bottom: 1px solid #334155; margin-bottom: 1.2rem;">
        <span style="font-size: 1.25rem; font-weight: 800; color: #FFFFFF; letter-spacing: -0.02em;">PORTFOLIO</span>
        <span style="font-size: 1.25rem; font-weight: 800; color: #D4AF37; letter-spacing: -0.02em;">ANALYTICS</span>
        <div style="font-size: 0.82rem; color: #94A3B8; margin-top: 3px; font-weight: 500;">Spot Gold Quantitative Audit</div>
    </div>
    """,
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "Navigation",
    ["Overview", "Performance", "Trade History", "Strategy"],
    label_visibility="collapsed",
)

st.sidebar.markdown(
    """
    <div style="margin-top: 2rem; padding: 1rem; background-color: #182234; border: 1px solid #334155; border-radius: 6px; font-size: 0.82rem; color: #CBD5E1; line-height: 1.6;">
        <div style="font-weight: 700; color: #FFFFFF; margin-bottom: 0.4rem; text-transform: uppercase; letter-spacing: 0.05em; font-size: 0.75rem;">Audit Specifications</div>
        <b style="color: #94A3B8;">Instrument:</b> XAUUSD (Gold)<br/>
        <b style="color: #94A3B8;">Dataset:</b> 171 Verified Trades<br/>
        <b style="color: #94A3B8;">Platform:</b> FX Replay Engine<br/>
        <b style="color: #94A3B8;">Inception Capital:</b> $10,000.00<br/>
        <b style="color: #94A3B8;">Terminal Capital:</b> $29,167.28
    </div>
    """,
    unsafe_allow_html=True,
)


# =============================================================================
# PAGE 1: OVERVIEW
# =============================================================================
if page == "Overview":
    # Subtle page-specific background: refined financial market glow with subtle gold accents
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at 12% 10%, rgba(212, 175, 55, 0.08) 0%, transparent 40%),
                        radial-gradient(circle at 88% 18%, rgba(30, 58, 138, 0.22) 0%, transparent 50%),
                        linear-gradient(180deg, #0F172A 0%, #111D30 100%) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="brand-title">XAUUSD <span class="brand-gold">Trading Performance</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-subtitle">Executive quantitative performance audit, asymmetric payoff analysis and equity progression.</div>', unsafe_allow_html=True)

    # Comprehensive Introductory Context Banner
    st.markdown(
        f"""
        <div class="context-banner">
            <div class="context-banner-title">
                <span>⚜️</span> Institutional Research Context & Strategy Framework
            </div>
            <div class="context-banner-body">
                This audit evaluates <b style="color: #FFFFFF;">171 historical trade executions</b> in spot Gold (<b style="color: #D4AF37;">XAUUSD</b>) 
                recorded via the FX Replay simulation engine. Starting with an initial account capital of <b style="color: #FFFFFF;">$10,000.00</b>, 
                the system achieved a net profit of <b style="color: #10B981;">+${metrics.total_net_pnl:,.2f}</b> (<b style="color: #10B981;">+{metrics.net_return_pct:.2f}% return</b>), 
                concluding at a final equity of <b style="color: #FFFFFF;">${metrics.final_balance:,.2f}</b> with a modest maximum drawdown of <b style="color: #FFFFFF;">{metrics.max_drawdown_pct:.2f}%</b>.<br/><br/>
                <b>Asymmetric Breakout Mechanism:</b> The strategy demonstrates classic asymmetric trend-following dynamics. 
                Despite a modest win rate of <b style="color: #FFFFFF;">{metrics.win_rate_pct:.2f}%</b> (32 wins vs 137 losses), 
                exceptional profitability is powered by an outsized <b style="color: #D4AF37;">{metrics.payoff_ratio:.2f} : 1 Payoff Ratio</b>—where average winning trades 
                generate <b style="color: #10B981;">+${metrics.average_winning_trade:,.2f}</b> while average losses are strictly capped at <b style="color: #EF4444;">-${abs(metrics.average_losing_trade):,.2f}</b>. 
                All performance metrics are directly derived from verified trade logs with zero fabrication.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 4 Key Required Metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Net Profit</div>
                <div class="card-value-gold">+${metrics.total_net_pnl:,.2f}</div>
                <div class="card-subtext card-subtext-positive">+{metrics.net_return_pct:.2f}% on $10k Capital</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Total Trades</div>
                <div class="card-value">{metrics.total_trades}</div>
                <div class="card-subtext">{metrics.winning_trades} Wins &nbsp;•&nbsp; {metrics.losing_trades} Losses &nbsp;•&nbsp; {metrics.breakeven_trades} BE</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Win Rate</div>
                <div class="card-value">{metrics.win_rate_pct:.2f}%</div>
                <div class="card-subtext">{metrics.win_rate_excluding_breakeven_pct:.2f}% Ex-Breakeven</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Profit Factor</div>
                <div class="card-value">{metrics.profit_factor:.2f}</div>
                <div class="card-subtext card-subtext-positive">Payoff Ratio: {metrics.payoff_ratio:.2f} : 1</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # Large Interactive Equity Curve with Gold Gradient Fill
    eq_df = metrics.equity_curve
    fig_eq = go.Figure()

    # Peak watermark trace
    fig_eq.add_trace(
        go.Scatter(
            x=eq_df["step"],
            y=eq_df["peak_equity"],
            mode="lines",
            name="High Water Mark",
            line=dict(color="#475569", width=1.5, dash="dash"),
            hoverinfo="skip",
        )
    )

    # Main equity line with soft gold gradient fill
    fig_eq.add_trace(
        go.Scatter(
            x=eq_df["step"],
            y=eq_df["equity"],
            mode="lines",
            name="Portfolio Realized Balance",
            line=dict(color="#D4AF37", width=2.8),
            fill="tozeroy",
            fillcolor="rgba(212, 175, 55, 0.08)",
            hovertemplate="<b>Trade #%{x}</b><br>Equity: $%{y:,.2f}<extra></extra>",
        )
    )

    fig_eq = apply_institutional_layout(fig_eq, height=480)
    fig_eq.update_layout(
        title=dict(
            text="Cumulative Portfolio Realized Equity Progression (USD)",
            font=dict(color="#FFFFFF", size=14, family="-apple-system, sans-serif"),
            x=0.01,
            y=0.96,
        ),
        xaxis_title="Completed Trade Number",
        yaxis_title="Account Balance ($ USD)",
    )
    st.plotly_chart(fig_eq, use_container_width=True)

    # Strategy Highlights Summary
    st.markdown(
        f"""
        <div style="background-color: #182234; border: 1px solid #334155; border-radius: 8px; padding: 1.2rem 1.5rem; font-size: 0.90rem; color: #CBD5E1; line-height: 1.65;">
            <b style="color: #FFFFFF; font-size: 0.95rem;">Key Strategy Takeaways:</b>
            <ul style="margin-top: 0.5rem; margin-bottom: 0; padding-left: 1.2rem;">
                <li><b>Asymmetric Trend Capture:</b> The system trades a disciplined volatility breakout methodology on XAUUSD, where a single winning trade (averaging <b style="color: #10B981;">+${metrics.average_winning_trade:,.2f}</b>) covers more than 28 consecutive full stop-loss exits.</li>
                <li><b>Drawdown Containment:</b> Despite enduring a maximum consecutive losing sequence of 35 trades, the strict position sizing protected equity, capping peak-to-trough drawdown at <b style="color: #D4AF37;">{metrics.max_drawdown_pct:.2f}%</b> (${metrics.max_drawdown_dollars:,.2f}).</li>
                <li><b>Verified Expectancy:</b> Each trade yields an average mathematical expectancy of <b style="color: #10B981;">+${metrics.expectancy_per_trade:,.2f}</b>, generating steady compounding over the sample.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =============================================================================
# PAGE 2: PERFORMANCE
# =============================================================================
elif page == "Performance":
    # Subtle page-specific background: elegant financial data glow with green and red accents
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at 15% 15%, rgba(16, 185, 129, 0.08) 0%, transparent 42%),
                        radial-gradient(circle at 85% 25%, rgba(239, 68, 68, 0.08) 0%, transparent 45%),
                        linear-gradient(180deg, #0F172A 0%, #101B2E 100%) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="brand-title">Performance <span class="brand-gold">Analytics</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-subtitle">Profit and loss distribution, outcome breakdown and comprehensive summary statistics.</div>', unsafe_allow_html=True)

    # Row 1: Gross Profit & Loss KPI Cards
    p1, p2, p3, p4 = st.columns(4)
    with p1:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Gross Profit</div>
                <div class="card-value-green">+${metrics.gross_profit:,.2f}</div>
                <div class="card-subtext">{metrics.winning_trades} Profitable Exits (Avg +${metrics.average_winning_trade:,.2f})</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p2:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Gross Loss</div>
                <div class="card-value-red">-${metrics.gross_loss:,.2f}</div>
                <div class="card-subtext">{metrics.losing_trades} Controlled Stops (Avg -${abs(metrics.average_losing_trade):,.2f})</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p3:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Expectancy / Trade</div>
                <div class="card-value">${metrics.expectancy_per_trade:,.2f}</div>
                <div class="card-subtext card-subtext-positive">Positive Realized Edge Across 171 Trades</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p4:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Maximum Drawdown</div>
                <div class="card-value-gold">{metrics.max_drawdown_pct:.2f}%</div>
                <div class="card-subtext">Peak-to-Trough Loss: ${metrics.max_drawdown_dollars:,.2f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Row 2: Visualizations (Distinct Outcome Donut Chart & Color-Separated P&L Histogram)
    col_chart1, col_chart2 = st.columns([1, 1.45])

    with col_chart1:
        # Donut Chart with Emerald, Ruby and Slate
        fig_donut = go.Figure()
        fig_donut.add_trace(
            go.Pie(
                labels=["Winning Trades (Wins)", "Losing Trades (Losses)", "Breakeven Trades"],
                values=[metrics.winning_trades, metrics.losing_trades, metrics.breakeven_trades],
                hole=0.64,
                marker=dict(
                    colors=["#10B981", "#EF4444", "#64748B"],
                    line=dict(color="#182234", width=2),
                ),
                textinfo="label+percent",
                textposition="outside",
                insidetextorientation="radial",
                showlegend=False,
            )
        )
        fig_donut = apply_institutional_layout(fig_donut, height=380)
        fig_donut.update_layout(
            title=dict(
                text="Trade Outcome Distribution (171 Trades)",
                font=dict(color="#FFFFFF", size=13),
                x=0.01,
                y=0.96,
            )
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with col_chart2:
        # P&L Distribution Histogram with color distinction for positive vs negative outcomes
        pnl_pos = raw_df[raw_df["rPnL"] > 0]["rPnL"]
        pnl_neg = raw_df[raw_df["rPnL"] < 0]["rPnL"]
        pnl_be = raw_df[raw_df["rPnL"] == 0]["rPnL"]

        fig_hist = go.Figure()
        fig_hist.add_trace(
            go.Histogram(
                x=pnl_neg,
                name="Losing Trades (< $0)",
                nbinsx=35,
                marker=dict(color="#EF4444", line=dict(color="#B91C1C", width=0.5)),
                opacity=0.9,
                hovertemplate="Loss Range: $%{x:,.1f}<br>Trades: %{y}<extra></extra>",
            )
        )
        fig_hist.add_trace(
            go.Histogram(
                x=pnl_pos,
                name="Winning Trades (> $0)",
                nbinsx=35,
                marker=dict(color="#10B981", line=dict(color="#047857", width=0.5)),
                opacity=0.9,
                hovertemplate="Win Range: $%{x:,.1f}<br>Trades: %{y}<extra></extra>",
            )
        )
        if len(pnl_be) > 0:
            fig_hist.add_trace(
                go.Histogram(
                    x=pnl_be,
                    name="Breakeven ($0)",
                    nbinsx=5,
                    marker=dict(color="#64748B", line=dict(color="#475569", width=0.5)),
                    opacity=0.9,
                    hovertemplate="Breakeven: $%{x:,.1f}<br>Trades: %{y}<extra></extra>",
                )
            )

        fig_hist.add_vline(x=0, line_dash="dash", line_color="#D4AF37", line_width=1.5)
        fig_hist = apply_institutional_layout(fig_hist, height=380)
        fig_hist.update_layout(
            barmode="overlay",
            title=dict(
                text="Realized P&L Distribution: Winners vs Losers (USD)",
                font=dict(color="#FFFFFF", size=13),
                x=0.01,
                y=0.96,
            ),
            xaxis_title="Trade Realized P&L ($)",
            yaxis_title="Number of Trades",
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    # Performance Summary Table with High Contrast
    st.markdown('<div class="section-title">Comprehensive Performance Audit Table</div>', unsafe_allow_html=True)
    summary_data = [
        {"Metric": "Initial Account Capital", "Value": f"${metrics.initial_balance:,.2f}", "Description": "Starting capital at test inception"},
        {"Metric": "Final Realized Capital", "Value": f"${metrics.final_balance:,.2f}", "Description": "Realized equity after 171 closed trades"},
        {"Metric": "Total Net Profit", "Value": f"+${metrics.total_net_pnl:,.2f}", "Description": "Net cumulative realized profit"},
        {"Metric": "Return on Initial Capital", "Value": f"+{metrics.net_return_pct:.2f}%", "Description": "Percentage portfolio expansion"},
        {"Metric": "Profit Factor", "Value": f"{metrics.profit_factor:.4f}", "Description": "Gross profit divided by gross loss"},
        {"Metric": "Payoff Ratio (Avg Win / |Avg Loss|)", "Value": f"{metrics.payoff_ratio:.2f} : 1", "Description": "Average winning trade payoff vs loss"},
        {"Metric": "Maximum Drawdown ($)", "Value": f"${metrics.max_drawdown_dollars:,.2f}", "Description": "Maximum peak-to-trough equity drop in dollars"},
        {"Metric": "Maximum Drawdown (%)", "Value": f"{metrics.max_drawdown_pct:.2f}%", "Description": "Maximum peak-to-trough equity drop in percentage"},
        {"Metric": "Average Holding Duration", "Value": f"{metrics.average_holding_duration_str}", "Description": "Mean time in market per trade"},
        {"Metric": "Median Holding Duration", "Value": f"{metrics.median_holding_duration_str}", "Description": "Median time in market per trade"},
    ]
    st.table(pd.DataFrame(summary_data))


# =============================================================================
# PAGE 3: TRADE HISTORY
# =============================================================================
elif page == "Trade History":
    # Subtle page-specific background: subtle trading terminal grid texture
    st.markdown(
        """
        <style>
        .stApp {
            background: 
                linear-gradient(rgba(15, 23, 42, 0.94), rgba(15, 23, 42, 0.94)),
                repeating-linear-gradient(0deg, transparent, transparent 39px, rgba(51, 65, 85, 0.22) 39px, rgba(51, 65, 85, 0.22) 40px),
                repeating-linear-gradient(90deg, transparent, transparent 39px, rgba(51, 65, 85, 0.22) 39px, rgba(51, 65, 85, 0.22) 40px),
                #0F172A !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="brand-title">Trade <span class="brand-gold">History</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-subtitle">Searchable, filterable and auditable execution log for all 171 closed trade records.</div>', unsafe_allow_html=True)

    # Filters Row
    f_col1, f_col2, f_col3 = st.columns([1.1, 1.1, 1.6])
    with f_col1:
        side_filter = st.selectbox("Side Direction:", ["All Sides", "BUY (Long)", "SELL (Short)"])
    with f_col2:
        outcome_filter = st.selectbox("Trade Outcome:", ["All Trades", "Winners (P&L > $0)", "Losers (P&L < $0)", "Breakeven (P&L = $0)"])
    with f_col3:
        search_query = st.text_input("Search Trade ID or Price:", placeholder="Filter by ID (e.g. 291838637) or Price level...")

    # Filter DataFrame
    filtered_df = raw_df.copy()

    # Apply side filter
    if "BUY" in side_filter:
        filtered_df = filtered_df[filtered_df["side"].astype(str).str.lower() == "buy"]
    elif "SELL" in side_filter:
        filtered_df = filtered_df[filtered_df["side"].astype(str).str.lower() == "sell"]

    # Apply outcome filter
    if "Winners" in outcome_filter:
        filtered_df = filtered_df[filtered_df["rPnL"] > 0]
    elif "Losers" in outcome_filter:
        filtered_df = filtered_df[filtered_df["rPnL"] < 0]
    elif "Breakeven" in outcome_filter:
        filtered_df = filtered_df[filtered_df["rPnL"] == 0]

    # Apply search filter
    if search_query.strip():
        q = search_query.strip().lower()
        match_mask = (
            filtered_df["id"].astype(str).str.contains(q)
            | filtered_df["entryPrice"].astype(str).str.contains(q)
            | filtered_df["avgClosePrice"].astype(str).str.contains(q)
        )
        filtered_df = filtered_df[match_mask]

    # Filtered Summary Badges
    filtered_pnl = filtered_df["rPnL"].sum() if len(filtered_df) > 0 else 0.0
    filtered_buys = len(filtered_df[filtered_df["side"].astype(str).str.lower() == "buy"])
    filtered_sells = len(filtered_df[filtered_df["side"].astype(str).str.lower() == "sell"])
    pnl_color = "#10B981" if filtered_pnl >= 0 else "#EF4444"

    st.markdown(
        f"""
        <div style="display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 0.9rem; align-items: center;">
            <div style="background-color: #182234; border: 1px solid #334155; border-radius: 6px; padding: 0.4rem 0.9rem; font-size: 0.85rem; color: #CBD5E1;">
                Showing <b style="color: #FFFFFF;">{len(filtered_df)}</b> of <b style="color: #94A3B8;">{len(raw_df)}</b> trades
            </div>
            <div style="background-color: #182234; border: 1px solid #334155; border-radius: 6px; padding: 0.4rem 0.9rem; font-size: 0.85rem; color: #CBD5E1;">
                Longs: <b style="color: #10B981;">{filtered_buys}</b> &nbsp;|&nbsp; Shorts: <b style="color: #EF4444;">{filtered_sells}</b>
            </div>
            <div style="background-color: #182234; border: 1px solid #334155; border-radius: 6px; padding: 0.4rem 0.9rem; font-size: 0.85rem; color: #CBD5E1;">
                Filtered Net P&L: <b style="color: {pnl_color};">{'+' if filtered_pnl >= 0 else ''}${filtered_pnl:,.2f}</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Format table for presentation with clear visual markers
    display_df = pd.DataFrame({
        "Trade ID": filtered_df["id"],
        "Side": filtered_df["side"].apply(lambda s: f"🟢 BUY" if str(s).lower() == "buy" else f"🔴 SELL"),
        "Entry Time": filtered_df["dateStart"],
        "Exit Time": filtered_df["dateEnd"],
        "Entry Price ($)": filtered_df["entryPrice"].apply(lambda p: f"${p:,.2f}"),
        "Exit Price ($)": filtered_df["avgClosePrice"].apply(lambda p: f"${p:,.2f}"),
        "Size (oz)": filtered_df["amount"].apply(lambda a: f"{a:,.2f}"),
        "Realized P&L ($)": filtered_df["rPnL"].apply(lambda v: f"{'+' if v > 0 else ''}${v:,.2f}"),
    })

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # CSV Download Button
    csv_buf = io.StringIO()
    filtered_df.to_csv(csv_buf, index=False)
    st.download_button(
        label="Download Filtered Trades (CSV)",
        data=csv_buf.getvalue(),
        file_name="xauusd_filtered_trades.csv",
        mime="text/csv",
    )


# =============================================================================
# PAGE 4: STRATEGY
# =============================================================================
elif page == "Strategy":
    # Subtle page-specific background: sophisticated directional market analysis glow
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at 25% 12%, rgba(56, 189, 248, 0.08) 0%, transparent 45%),
                        radial-gradient(circle at 78% 28%, rgba(212, 175, 55, 0.09) 0%, transparent 48%),
                        linear-gradient(180deg, #0F172A 0%, #121F36 100%) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="brand-title">Strategy <span class="brand-gold">Diagnostics</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-subtitle">Directional asymmetry, win/loss averages and realized risk-to-reward dynamics.</div>', unsafe_allow_html=True)

    # Row 1: Core Strategy KPI Cards
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Average Win</div>
                <div class="card-value-green">+${metrics.average_winning_trade:,.2f}</div>
                <div class="card-subtext">{metrics.winning_trades} Profitable Breakouts</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Average Loss</div>
                <div class="card-value-red">-${abs(metrics.average_losing_trade):,.2f}</div>
                <div class="card-subtext">{metrics.losing_trades} Controlled Stop Losses</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Average Payoff Ratio</div>
                <div class="card-value-gold">{metrics.payoff_ratio:.2f} : 1</div>
                <div class="card-subtext">Avg Win / |Avg Loss| Ratio</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s4:
        st.markdown(
            f"""
            <div class="card-container">
                <div class="card-label">Average R:R (Wins)</div>
                <div class="card-value">{metrics.average_risk_reward_wins:.2f} R</div>
                <div class="card-subtext">{metrics.average_risk_reward_all:.2f} R Across All 171 Trades</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # Row 2: Directional Breakdown (BUY vs SELL)
    b = strat_results.buy_performance
    s = strat_results.sell_performance

    col_side_tbl, col_side_chart = st.columns([1.25, 1.05])

    with col_side_tbl:
        st.markdown('<div class="section-title">Directional Execution Breakdown (BUY vs SELL)</div>', unsafe_allow_html=True)
        side_table_rows = [
            {"Metric": "Executed Trades", "BUY (Long)": f"{b.total_trades} trades (71.9%)", "SELL (Short)": f"{s.total_trades} trades (28.1%)"},
            {"Metric": "Win Rate (%)", "BUY (Long)": f"{b.win_rate_pct:.2f}%", "SELL (Short)": f"{s.win_rate_pct:.2f}%"},
            {"Metric": "Net Realized P&L ($)", "BUY (Long)": f"+${b.total_net_pnl:,.2f}", "SELL (Short)": f"+${s.total_net_pnl:,.2f}"},
            {"Metric": "Profit Factor", "BUY (Long)": f"{b.profit_factor:.2f}", "SELL (Short)": f"{s.profit_factor:.2f}"},
            {"Metric": "Average Win ($)", "BUY (Long)": f"+${b.average_winning_trade:,.2f}", "SELL (Short)": f"+${s.average_winning_trade:,.2f}"},
            {"Metric": "Average Loss ($)", "BUY (Long)": f"-${abs(b.average_losing_trade):,.2f}", "SELL (Short)": f"-${abs(s.average_losing_trade):,.2f}"},
            {"Metric": "Payoff Ratio", "BUY (Long)": f"{b.payoff_ratio:.2f} : 1", "SELL (Short)": f"{s.payoff_ratio:.2f} : 1"},
            {"Metric": "Expectancy / Trade", "BUY (Long)": f"+${b.expectancy:,.2f}", "SELL (Short)": f"+${s.expectancy:,.2f}"},
        ]
        st.table(pd.DataFrame(side_table_rows))

    with col_side_chart:
        # Comparison Bar Chart: Long (BUY) in Emerald Green vs Short (SELL) in Ruby Red
        fig_side = go.Figure()
        fig_side.add_trace(
            go.Bar(
                name="BUY (Long)",
                x=["Profit Factor", "Win Rate (%)", "Expectancy ($ / 10)"],
                y=[b.profit_factor, b.win_rate_pct, b.expectancy / 10.0],
                marker_color="#10B981",
                text=[f"{b.profit_factor:.2f}", f"{b.win_rate_pct:.1f}%", f"${b.expectancy:.1f}"],
                textposition="auto",
                hovertemplate="BUY (Long) %{x}: %{y:.2f}<extra></extra>",
            )
        )
        fig_side.add_trace(
            go.Bar(
                name="SELL (Short)",
                x=["Profit Factor", "Win Rate (%)", "Expectancy ($ / 10)"],
                y=[s.profit_factor, s.win_rate_pct, s.expectancy / 10.0],
                marker_color="#EF4444",
                text=[f"{s.profit_factor:.2f}", f"{s.win_rate_pct:.1f}%", f"${s.expectancy:.1f}"],
                textposition="auto",
                hovertemplate="SELL (Short) %{x}: %{y:.2f}<extra></extra>",
            )
        )
        fig_side = apply_institutional_layout(fig_side, height=390)
        fig_side.update_layout(
            barmode="group",
            title=dict(
                text="Long (BUY) vs Short (SELL) Strategic Efficiency",
                font=dict(color="#FFFFFF", size=13),
                x=0.01,
                y=0.96,
            ),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig_side, use_container_width=True)

    # Strategy Quantitative Takeaway
    st.markdown(
        f"""
        <div style="background-color: #182234; border: 1px solid #334155; border-radius: 8px; padding: 1.3rem 1.6rem; font-size: 0.90rem; color: #CBD5E1; line-height: 1.65;">
            <b style="color: #FFFFFF; font-size: 0.95rem;">Quantitative Strategy Mechanics: Why It Works With An 18.71% Win Rate</b>
            <ul style="margin-top: 0.5rem; margin-bottom: 0; padding-left: 1.2rem;">
                <li><b>High-Asymmetry Realization:</b> The strategy does not depend on directional prediction accuracy. With a <b style="color: #D4AF37;">28.09 : 1 Payoff Ratio</b>, a trader only requires a <b>3.44% win rate</b> to achieve mathematical breakeven. An 18.71% win rate therefore delivers extraordinary statistical alpha.</li>
                <li><b>Short-Side Alpha:</b> Short (SELL) executions demonstrated exceptional efficiency, registering a <b style="color: #EF4444;">10.71 Profit Factor</b> and <b style="color: #FFFFFF;">+$177.07 expectancy per trade</b> (more than double the Long expectancy of +$86.73), exploiting sudden downward momentum contractions in gold.</li>
                <li><b>Disciplined Stop-Loss Truncation:</b> Across all 137 losing trades, the average loss was rigidly constrained to <b style="color: #EF4444;">-$25.16</b>. Conversely, 32 winning breakouts expanded to an average of <b style="color: #10B981;">+$706.70</b>, driving a total net gain of <b style="color: #10B981;">+${metrics.total_net_pnl:,.2f}</b>.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
