import numpy as np
from app.strategies.base import BaseStrategy
from app.strategies.builtin.indicators import sma


class MACrossStrategy(BaseStrategy):
    fast_period = 5
    slow_period = 20
    volume_filter = True
    volume_multiplier = 1.5

    def init(self):
        super().init()
        close = self.data.Close
        self.sma_fast = self.I(sma, close, self.fast_period, name="SMA_fast")
        self.sma_slow = self.I(sma, close, self.slow_period, name="SMA_slow")
        self.vol_avg = self.I(sma, self.data.Volume, 20, name="Vol_MA20")

    def should_buy(self) -> bool:
        if len(self.data) < self.slow_period + 1:
            return False
        cross = self.sma_fast[-2] <= self.sma_slow[-2] and self.sma_fast[-1] > self.sma_slow[-1]
        if not cross:
            return False
        if self.volume_filter and self.vol_avg[-1] > 0:
            if self.data.Volume[-1] < self.vol_avg[-1] * self.volume_multiplier:
                return False
        return True

    def should_sell(self) -> bool:
        if len(self.data) < self.slow_period + 1:
            return False
        return self.sma_fast[-2] >= self.sma_slow[-2] and self.sma_fast[-1] < self.sma_slow[-1]
