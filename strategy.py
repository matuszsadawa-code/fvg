from backtesting import Strategy
from backtesting.lib import crossover
import pandas as pd
import pandas_ta as ta

class FVGStrategy(Strategy):
    """
    A trading strategy based on Fair Value Gaps (FVG) with ATR-based Stop Loss.
    """
    # --- Strategy Parameters ---
    # These can be optimized later.
    atr_multiplier = 0.2
    rr_ratio = 2.0

    def init(self):
        """
        Initialize strategy indicators.
        """
        # Calculate ATR. pandas-ta can return NaNs for the initial period.
        # backtesting.py requires a clean array, so we calculate it manually
        # and backfill the initial NaN values.
        atr_series = ta.atr(self.data.High.s, self.data.Low.s, self.data.Close.s, length=14)
        atr_series.fillna(method='bfill', inplace=True)
        self.atr = self.I(lambda: atr_series) # Register the cleaned series as an indicator

        # To keep track of FVG levels and avoid re-trading the same gap
        self.traded_fvgs = []

    def next(self):
        """
        Main strategy logic executed on each bar.
        """
        # We need at least 3 bars to identify an FVG pattern
        if len(self.data.Close) < 3:
            return

        # --- FVG Identification ---
        # FVG is a 3-candle pattern. We look at the last three closed candles.
        # Index -1 is the most recent closed candle, -2 is the one before, -3 is the oldest.
        highs = self.data.High
        lows = self.data.Low

        # Bullish FVG (gap between candle -3 high and candle -1 low)
        bullish_fvg_top = highs[-3]
        bullish_fvg_bottom = lows[-1]

        # Bearish FVG (gap between candle -3 low and candle -1 high)
        bearish_fvg_bottom = lows[-3]
        bearish_fvg_top = highs[-1]

        # --- Logic for Bullish FVG ---
        # Condition: The low of the most recent candle (-1) is higher than the high of the oldest candle (-3)
        if lows[-1] > highs[-3]:
            fvg_top = lows[-1]
            fvg_bottom = highs[-3]
            fvg_midpoint = (fvg_top + fvg_bottom) / 2

            # Check if this FVG has already been traded
            if (fvg_top, fvg_bottom) not in self.traded_fvgs:
                # Place a buy limit order at the midpoint of the FVG
                entry_price = fvg_midpoint
                # SL is based on the low of the candle preceding the FVG pattern (candle -3)
                stop_loss = lows[-3] - (self.atr[-1] * self.atr_multiplier)
                take_profit = entry_price + (entry_price - stop_loss) * self.rr_ratio

                # Place the order only if we don't have an open position
                if not self.position:
                    self.buy(limit=entry_price, sl=stop_loss, tp=take_profit)
                    self.traded_fvgs.append((fvg_top, fvg_bottom))

        # --- Logic for Bearish FVG ---
        # Condition: The high of the most recent candle (-1) is lower than the low of the oldest candle (-3)
        if highs[-1] < lows[-3]:
            fvg_top = lows[-3]
            fvg_bottom = highs[-1]
            fvg_midpoint = (fvg_top + fvg_bottom) / 2

            if (fvg_top, fvg_bottom) not in self.traded_fvgs:
                entry_price = fvg_midpoint
                # SL is based on the high of the candle preceding the FVG pattern (candle -3)
                stop_loss = highs[-3] + (self.atr[-1] * self.atr_multiplier)
                take_profit = entry_price - (stop_loss - entry_price) * self.rr_ratio

                if not self.position:
                    self.sell(limit=entry_price, sl=stop_loss, tp=take_profit)
                    self.traded_fvgs.append((fvg_top, fvg_bottom))

# Note: This is the core logic. It will be integrated with the backtester in the next step.
