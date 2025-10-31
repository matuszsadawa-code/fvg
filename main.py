import streamlit as st
from data_fetcher import fetch_bybit_data
from strategy import FVGStrategy
from backtesting import Backtest
import pandas as pd
import plotly.graph_objects as go

# --- Page Configuration ---
st.set_page_config(
    page_title="FVG Backtesting Dashboard",
    page_icon="📈",
    layout="wide"
)

# --- Main Title ---
st.title("Fair Value Gap (FVG) Backtesting Dashboard")

# --- Sidebar for User Inputs ---
st.sidebar.header("⚙️ Backtest Configuration")

# -- Data Parameters --
st.sidebar.subheader("Data Parameters")
symbol = st.sidebar.text_input("Symbol (e.g., BTCUSDT)", "BTCUSDT")
timeframe = st.sidebar.selectbox(
    "Timeframe",
    ['1h', '4h', '1d', '15m', '5m'],
    index=0  # Default to '1h'
)
limit = st.sidebar.slider("Number of Candles", 500, 5000, 1000)

# -- Strategy Parameters --
st.sidebar.subheader("Strategy Parameters")
atr_multiplier = st.sidebar.slider("ATR Multiplier for SL", 0.1, 2.0, 0.2, 0.1)
rr_ratio = st.sidebar.slider("Risk/Reward Ratio", 1.0, 5.0, 2.0, 0.5)

# --- Run Backtest Button ---
if st.sidebar.button("🚀 Run Backtest"):

    with st.spinner('Fetching data and running backtest... Please wait.'):
        # 1. Fetch Data
        data = fetch_bybit_data(symbol=symbol, timeframe=timeframe, limit=limit)

        if data is None or data.empty:
            st.error("Failed to fetch data. The ByBit API might be temporarily unavailable or the symbol is incorrect. Please try again later.")
        else:
            st.success(f"Successfully fetched {len(data)} candles for {symbol}.")

            # 2. Configure and Run Backtest
            FVGStrategy.atr_multiplier = atr_multiplier
            FVGStrategy.rr_ratio = rr_ratio

            # Capitalize columns for backtesting.py
            data.columns = [col.capitalize() for col in data.columns]

            bt = Backtest(
                data,
                FVGStrategy,
                cash=100_000,
                commission=.00075,
                margin=1.0,
                exclusive_orders=True
            )

            stats = bt.run()

            # 3. Display Results
            st.header("Backtest Results")

            # --- Key Metrics ---
            st.subheader("Key Performance Indicators")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Return [%]", f"{stats['Return [%]']:.2f}")
            col2.metric("Win Rate [%]", f"{stats['Win Rate [%]']:.2f}")
            col3.metric("Max. Drawdown [%]", f"{stats['Max. Drawdown [%]']:.2f}")
            col4.metric("# Trades", stats['# Trades'])

            # --- Equity Curve ---
            st.subheader("Equity Curve")
            st.line_chart(stats['_equity_curve']['Equity'])

            st.subheader("Full Statistics")
            st.dataframe(stats)

            st.subheader("Trade Log")
            st.dataframe(stats['_trades'])

else:
    st.info("Adjust the parameters in the sidebar and click 'Run Backtest' to start.")
