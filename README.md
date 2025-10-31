# FVG Backtesting Dashboard for ByBit

This project is an interactive web dashboard for backtesting a trading strategy based on Fair Value Gaps (FVG) on ByBit chart data.

## Features

- **Interactive Dashboard:** Built with Streamlit for easy use.
- **Customizable Backtests:** Configure symbol, timeframe, and number of candles.
- **Strategy Tuning:** Adjust key strategy parameters like ATR multiplier for Stop Loss and the Risk/Reward ratio.
- **Performance Analysis:** View key metrics (Return, Win Rate, Max Drawdown), equity curve, and a detailed trade log.

## Strategy Logic

- **Entry:** A limit order is placed at the midpoint of a detected Fair Value Gap.
- **Stop Loss:** Placed at the high/low of the candle preceding the FVG candle, with an added buffer calculated using the Average True Range (ATR).
- **Take Profit:** Determined by a fixed Risk/Reward ratio.

## How to Use

### 1. Installation

First, clone the repository and navigate into the project directory. Then, install the required Python libraries using the `requirements.txt` file:

```bash
pip install -r requirements.txt
```

### 2. Running the Application

To start the Streamlit dashboard, run the following command in your terminal:

```bash
streamlit run main.py
```

The application will open in a new tab in your web browser.

### 3. Performing a Backtest

1.  Open the dashboard in your browser.
2.  Use the sidebar on the left to configure the backtest parameters:
    -   **Data Parameters:** Set the trading symbol (e.g., `BTCUSDT`), timeframe, and the number of historical candles to test on.
    -   **Strategy Parameters:** Adjust the ATR multiplier and R/R ratio.
3.  Click the **"Run Backtest"** button.
4.  The results will be displayed on the main page.
