"""Technical indicators in pure Python (standard library only).

Every function is deterministic and side-effect free. Inputs are plain
lists of floats (oldest first). Outputs are floats or lists aligned with
the input, using None where an indicator is not yet defined.

Educational tooling only — not financial advice.
"""

def sma(values, period):
    """Simple moving average. Returns list with None for the warm-up bars."""
    out = []
    window = []
    total = 0.0
    for v in values:
        window.append(v)
        total += v
        if len(window) > period:
            total -= window.pop(0)
        out.append(total / period if len(window) == period else None)
    return out


def ema(values, period):
    """Exponential moving average (k = 2/(period+1)), seeded with first value."""
    if not values:
        return []
    k = 2.0 / (period + 1)
    out = [float(values[0])]
    for v in values[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out


def rsi(closes, period=14):
    """Relative Strength Index (Wilder smoothing). Returns list, None in warm-up."""
    n = len(closes)
    out = [None] * n
    if n <= period:
        return out
    gains, losses = [], []
    for i in range(1, n):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0.0))
        losses.append(max(-d, 0.0))
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    def _rsi(ag, al):
        if al == 0:
            return 100.0
        rs = ag / al
        return 100.0 - (100.0 / (1.0 + rs))
    out[period] = _rsi(avg_gain, avg_loss)
    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        out[i + 1] = _rsi(avg_gain, avg_loss)
    return out


def macd(closes, fast=12, slow=26, signal=9):
    """MACD line, signal line and histogram. Returns (macd, signal, hist)."""
    ema_fast = ema(closes, fast)
    ema_slow = ema(closes, slow)
    line = [f - s for f, s in zip(ema_fast, ema_slow)]
    sig = ema(line, signal)
    hist = [m - s for m, s in zip(line, sig)]
    return line, sig, hist


def true_ranges(highs, lows, closes):
    out = []
    for i in range(len(highs)):
        if i == 0:
            out.append(highs[i] - lows[i])
        else:
            out.append(max(
                highs[i] - lows[i],
                abs(highs[i] - closes[i - 1]),
                abs(lows[i] - closes[i - 1]),
            ))
    return out


def atr(highs, lows, closes, period=14):
    """Average True Range (simple average of the last `period` true ranges)."""
    trs = true_ranges(highs, lows, closes)
    return sma(trs, period)


def bollinger(closes, period=20, mult=2.0):
    """Bollinger Bands. Returns (middle, upper, lower) lists with None warm-up."""
    mid = sma(closes, period)
    upper, lower = [], []
    for i, m in enumerate(mid):
        if m is None:
            upper.append(None)
            lower.append(None)
            continue
        window = closes[i - period + 1:i + 1]
        var = sum((x - m) ** 2 for x in window) / period
        sd = var ** 0.5
        upper.append(m + mult * sd)
        lower.append(m - mult * sd)
    return mid, upper, lower


def pct_change(values):
    """Simple returns series (first element None)."""
    out = [None]
    for i in range(1, len(values)):
        prev = values[i - 1]
        out.append((values[i] - prev) / prev if prev else None)
    return out


def correlation(xs, ys):
    """Pearson correlation of two equal-length series (None-safe pairs)."""
    pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pairs) < 2:
        return None
    mx = sum(p[0] for p in pairs) / len(pairs)
    my = sum(p[1] for p in pairs) / len(pairs)
    cov = sum((x - mx) * (y - my) for x, y in pairs)
    vx = sum((x - mx) ** 2 for x, _ in pairs)
    vy = sum((y - my) ** 2 for _, y in pairs)
    if vx == 0 or vy == 0:
        return None
    return cov / (vx * vy) ** 0.5


def max_drawdown(equity):
    """Worst peak-to-trough drawdown of an equity curve, as a positive fraction."""
    peak = None
    worst = 0.0
    for v in equity:
        if peak is None or v > peak:
            peak = v
        if peak:
            worst = max(worst, (peak - v) / peak)
    return worst


def current_drawdown(equity):
    """Drawdown from the running peak to the latest value, as a positive fraction."""
    if not equity:
        return 0.0
    peak = max(equity)
    if peak == 0:
        return 0.0
    return (peak - equity[-1]) / peak
