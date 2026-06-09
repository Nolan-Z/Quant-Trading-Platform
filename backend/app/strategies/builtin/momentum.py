import numpy as np
from app.strategies.base import BaseStrategy
from app.strategies.builtin.indicators import roc, rsi


class MomentumStrategy(BaseStrategy):
    lookback_period = 20
    threshold_pct = 0.05
    exit_threshold_pct = -0.03
    rsi_period = 14
    rsi_overbought = 70

    def init(self):
        super().init()
        close = self.data.Close
        self.momentum = self.I(roc, close, self.lookback_period, name="Momentum")
        self.rsi = self.I(rsi, close, self.rsi_period, name="RSI")

    def should_buy(self) -> bool:
        if len(self.data) < self.lookback_period + 1:
            return False
        if self.momentum[-1] is None or np.isnan(self.momentum[-1]):
            return False
        if self.momentum[-1] < self.threshold_pct:
            return False
        if self.rsi[-1] is not None and self.rsi[-1] > self.rsi_overbought:
            return False
        return True

    def should_sell(self) -> bool:
        if len(self.data) < self.lookback_period + 1:
            return False
        if self.momentum[-1] is None or np.isnan(self.momentum[-1]):
            return False
        if self.momentum[-1] < self.exit_threshold_pct:
            return True
        if self.rsi[-1] is not None and self.rsi[-1] > self.rsi_overbought:
            return True
        return False
