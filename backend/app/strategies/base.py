from abc import ABC, abstractmethod

import pandas as pd
import pandas_ta as ta
from backtesting import Strategy


class AShareStrategy(Strategy):
    commission_rate = 0.0003
    stamp_tax = 0.001
    min_commission = 5.0

    fast_period = 5
    slow_period = 20
    stock_code: str = ""

    def init(self):
        self._buy_bar_index: dict = {}
        self._setup_indicators()

    def _setup_indicators(self):
        pass

    def next(self):
        pass

    def buy(self, **kwargs):
        if self._is_limit_up():
            return None
        if self.data.Volume[-1] == 0:
            return None
        order = super().buy(**kwargs)
        if order:
            self._buy_bar_index[order] = len(self.data) - 1
        return order

    def sell(self, **kwargs):
        current_bar = len(self.data) - 1
        for order, buy_bar in list(self._buy_bar_index.items()):
            if current_bar <= buy_bar:
                return None
        if self._is_limit_down():
            return None
        if self.data.Volume[-1] == 0:
            return None
        return super().sell(**kwargs)

    def _is_limit_up(self) -> bool:
        if len(self.data) < 2:
            return False
        prev_close = self.data.Close[-2]
        limit_pct = 0.20 if self._is_gem_star() else 0.10
        return self.data.Close[-1] >= prev_close * (1 + limit_pct - 0.001)

    def _is_limit_down(self) -> bool:
        if len(self.data) < 2:
            return False
        prev_close = self.data.Close[-2]
        limit_pct = 0.20 if self._is_gem_star() else 0.10
        return self.data.Close[-1] <= prev_close * (1 - limit_pct + 0.001)

    def _is_gem_star(self) -> bool:
        code = self.stock_code
        return code.startswith(("300", "301", "688"))


class BaseStrategy(AShareStrategy):
    @abstractmethod
    def should_buy(self) -> bool:
        pass

    @abstractmethod
    def should_sell(self) -> bool:
        pass

    def next(self):
        if not self.position:
            if self.should_buy():
                self.buy()
        else:
            if self.should_sell():
                self.sell()
