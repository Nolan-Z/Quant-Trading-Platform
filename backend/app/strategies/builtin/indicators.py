import numpy as np


def sma(data: np.ndarray, period: int) -> np.ndarray:
    out = np.full_like(data, np.nan, dtype=float)
    cs = np.cumsum(data, dtype=float)
    out[period - 1:] = (cs[period - 1:] - np.concatenate(([0.0], cs[:-period]))) / period
    return out


def ema(data: np.ndarray, period: int) -> np.ndarray:
    alpha = 2.0 / (period + 1)
    out = np.empty_like(data, dtype=float)
    out[0] = data[0]
    for i in range(1, len(data)):
        out[i] = alpha * data[i] + (1 - alpha) * out[i - 1]
    return out


def rsi(data: np.ndarray, period: int = 14) -> np.ndarray:
    out = np.full(len(data), np.nan, dtype=float)
    deltas = np.diff(data)
    gains = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)

    avg_gain = np.convolve(gains, np.ones(period) / period, mode="valid")
    avg_loss = np.convolve(losses, np.ones(period) / period, mode="valid")

    rs = np.where(avg_loss == 0, 100.0, avg_gain / avg_loss)
    rsi_vals = 100.0 - 100.0 / (1.0 + rs)
    out[period:] = rsi_vals
    return out


def bollinger_bands(data: np.ndarray, period: int = 20, num_std: float = 2.0):
    mid = sma(data, period)

    cs = np.cumsum(data ** 2, dtype=float)
    sum_sq = np.full(len(data), np.nan, dtype=float)
    sum_sq[period - 1:] = cs[period - 1:] - np.concatenate(([0.0], cs[:-period]))
    sum_x = np.full(len(data), np.nan, dtype=float)
    sum_x[period - 1:] = (
        np.cumsum(data, dtype=float)[period - 1:]
        - np.concatenate(([0.0], np.cumsum(data, dtype=float)[:-period]))
    )
    count_w = np.full(len(data), np.nan, dtype=float)
    count_w[period - 1:] = period

    variance = sum_sq / count_w - (sum_x / count_w) ** 2
    variance = np.maximum(variance, 0.0)
    std = np.sqrt(variance)

    out_upper = mid + num_std * std
    out_lower = mid - num_std * std
    return out_upper, mid, out_lower


def roc(data: np.ndarray, period: int) -> np.ndarray:
    out = np.full(len(data), np.nan, dtype=float)
    out[period:] = (data[period:] - data[:-period]) / data[:-period]
    return out
