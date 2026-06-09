import numpy as np
from app.strategies.base import BaseStrategy
from app.strategies.builtin.indicators import bollinger_bands, rsi


class MeanReversionStrategy(BaseStrategy):
    bb_period = 20
    bb_std = 2.0
    rsi_period = 14
    rsi_oversold = 30
    rsi_overbought = 70

    def init(self):
        super().init()
        close = self.data.Close
        self.bb_upper = self.I(
            lambda x: bollinger_bands(x, self.bb_period, self.bb_std)[0], close, name="BB_Upper"
        )
        self.bb_mid = self.I(
            lambda x: bollinger_bands(x, self.bb_period, self.bb_std)[1], close, name="BB_Mid"
        )
        self.bb_lower = self.I(
            lambda x: bollinger_bands(x, self.bb_period, self.bb_std)[2], close, name="BB_Lower"
        )
        self.rsi = self.I(rsi, close, self.rsi_period, name="RSI")

    def should_buy(self) -> bool:
        if len(self.data) < self.bb_period + 1:
            return False
        if self.bb_lower[-1] is None or np.isnan(self.bb_lower[-1]):
            return False
        at_lower_band = self.data.Close[-1] <= self.bb_lower[-1]
        rsi_oversold = self.rsi[-1] is not None and self.rsi[-1] < self.rsi_oversold
        return at_lower_band and rsi_oversold

    def should_sell(self) -> bool:
        if len(self.data) < self.bb_period + 1:
            return False
        if self.bb_upper[-1] is None or np.isnan(self.bb_upper[-1]):
            return False
        at_upper_band = self.data.Close[-1] >= self.bb_upper[-1]
        rsi_overbought = self.rsi[-1] is not None and self.rsi[-1] > self.rsi_overbought
        return at_upper_band or rsi_overbought
