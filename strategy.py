from backtesting import Strategy
import pandas as pd
import pandas_ta as ta

class FVGStrategy(Strategy):
    """
    A trading strategy based on Fair Value Gaps (FVG) with advanced filtering.
    """
    # --- Base Strategy Parameters ---
    atr_multiplier = 0.2
    rr_ratio = 2.0

    # --- Auto Threshold Filter Parameters ---
    use_auto_threshold = True  # Toggle the filter on/off
    higher_tf_multiplier = 4   # e.g., On 1h chart, this would mean a 4h higher timeframe

    def init(self):
        """
        Initialize strategy indicators and state variables.
        """
        # --- ATR for Stop Loss ---
        atr_series = ta.atr(self.data.High.s, self.data.Low.s, self.data.Close.s, length=14)
        atr_series.fillna(method='bfill', inplace=True)
        self.atr = self.I(lambda: atr_series)

        # --- Variables for Auto Threshold ---
        self.cum_abs_delta_per = 0.0
        self.delta_count = 0
        self.threshold = 0.0
        self.last_higher_tf_bar_index = -1

        # --- State Variables ---
        self.traded_fvgs = []

    def next(self):
        """
        Main strategy logic executed on each bar.
        """
        if len(self.data.Close) < 3:
            return

        # --- Auto Threshold Logic ---
        # Calculate the bar index for the start of the current higher timeframe period
        current_bar_index = len(self.data.Close) - 1
        higher_tf_bar_start_index = (current_bar_index // self.higher_tf_multiplier) * self.higher_tf_multiplier

        # Check if a new higher timeframe bar has begun
        is_new_higher_tf = higher_tf_bar_start_index > self.last_higher_tf_bar_index

        if is_new_higher_tf:
            # Calculate the threshold based on the previous HTF period's volatility
            if self.delta_count > 0:
                avg_delta = self.cum_abs_delta_per / self.delta_count
                self.threshold = 2.0 * avg_delta
            else:
                self.threshold = 0.0

            # Reset accumulators for the new HTF period
            self.cum_abs_delta_per = 0.0
            self.delta_count = 0
            self.last_higher_tf_bar_index = higher_tf_bar_start_index

        # Accumulate price changes for the current HTF period
        delta_per = (self.data.Close[-1] - self.data.Close[-2]) / self.data.Close[-2]
        self.cum_abs_delta_per += abs(delta_per)
        self.delta_count += 1

        # --- FVG Identification ---
        highs = self.data.High
        lows = self.data.Low

        # Bullish FVG
        is_bullish_fvg = lows[-1] > highs[-3]

        # Bearish FVG
        is_bearish_fvg = highs[-1] < lows[-3]

        # --- Entry Logic ---
        if not self.position:
            # Bullish Entry
            if is_bullish_fvg:
                # Apply Auto Threshold filter if enabled
                price_change_on_prev_bar = (self.data.Close[-2] - self.data.Close[-3]) / self.data.Close[-3]
                is_significant_move = abs(price_change_on_prev_bar) > self.threshold if self.use_auto_threshold else True

                if is_significant_move:
                    fvg_top = lows[-1]
                    fvg_bottom = highs[-3]
                    if (fvg_top, fvg_bottom) not in self.traded_fvgs:
                        entry_price = (fvg_top + fvg_bottom) / 2
                        # SL is based on the low of the FVG candle (candle -2)
                        stop_loss = lows[-2] - (self.atr[-1] * self.atr_multiplier)
                        take_profit = entry_price + (entry_price - stop_loss) * self.rr_ratio
                        self.buy(limit=entry_price, sl=stop_loss, tp=take_profit)
                        self.traded_fvgs.append((fvg_top, fvg_bottom))

            # Bearish Entry
            elif is_bearish_fvg:
                # Apply Auto Threshold filter if enabled
                price_change_on_prev_bar = (self.data.Close[-2] - self.data.Close[-3]) / self.data.Close[-3]
                is_significant_move = abs(price_change_on_prev_bar) > self.threshold if self.use_auto_threshold else True

                if is_significant_move:
                    fvg_top = lows[-3]
                    fvg_bottom = highs[-1]
                    if (fvg_top, fvg_bottom) not in self.traded_fvgs:
                        entry_price = (fvg_top + fvg_bottom) / 2
                        # SL is based on the high of the FVG candle (candle -2)
                        stop_loss = highs[-2] + (self.atr[-1] * self.atr_multiplier)
                        take_profit = entry_price - (stop_loss - entry_price) * self.rr_ratio
                        self.sell(limit=entry_price, sl=stop_loss, tp=take_profit)
                        self.traded_fvgs.append((fvg_top, fvg_bottom))
