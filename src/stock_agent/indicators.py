from __future__ import annotations

from statistics import mean
from typing import Any

from stock_agent.state import Signal


def compute_indicators(rows: list[dict[str, Any]]) -> dict[str, Any]:
    closes = [float(row["close"]) for row in rows]
    volumes = [float(row["volume"]) for row in rows]

    latest = closes[-1]
    previous = closes[-2]
    ma20 = _sma(closes, 20)
    ma50 = _sma(closes, 50)
    rsi14 = _rsi(closes, 14)
    high_52w = max(closes)
    low_52w = min(closes)
    volume_ratio = volumes[-1] / mean(volumes[-20:]) if len(volumes) >= 20 and mean(volumes[-20:]) else 1.0

    one_day_change = _pct_change(previous, latest)
    period_change = _pct_change(closes[0], latest)
    distance_to_high = _pct_change(high_52w, latest)
    distance_to_low = _pct_change(low_52w, latest)

    return {
        "latest_close": round(latest, 4),
        "one_day_change_pct": round(one_day_change, 2),
        "period_change_pct": round(period_change, 2),
        "ma20": round(ma20, 4),
        "ma50": round(ma50, 4),
        "rsi14": round(rsi14, 2),
        "high_in_period": round(high_52w, 4),
        "low_in_period": round(low_52w, 4),
        "distance_to_high_pct": round(distance_to_high, 2),
        "distance_to_low_pct": round(distance_to_low, 2),
        "volume_ratio_20d": round(volume_ratio, 2),
    }


def classify_signal(indicators: dict[str, Any]) -> tuple[Signal, list[str]]:
    score = 0
    rationale: list[str] = []
    price = float(indicators["latest_close"])
    ma20 = float(indicators["ma20"])
    ma50 = float(indicators["ma50"])
    rsi = float(indicators["rsi14"])
    period_change = float(indicators["period_change_pct"])
    volume_ratio = float(indicators["volume_ratio_20d"])

    if price > ma20 > ma50:
        score += 2
        rationale.append("价格位于 MA20 和 MA50 上方，短中期趋势偏强。")
    elif price < ma20 < ma50:
        score -= 2
        rationale.append("价格位于 MA20 和 MA50 下方，短中期趋势偏弱。")
    else:
        rationale.append("均线结构分化，趋势确认度一般。")

    if 45 <= rsi <= 65:
        score += 1
        rationale.append("RSI 处于相对健康区间，暂未明显过热或过冷。")
    elif rsi > 70:
        score -= 1
        rationale.append("RSI 高于 70，短线存在过热和回撤风险。")
    elif rsi < 30:
        score += 1
        rationale.append("RSI 低于 30，可能存在超卖修复机会。")

    if period_change > 10:
        score += 1
        rationale.append("观察周期内累计涨幅较好，动量仍在。")
    elif period_change < -10:
        score -= 1
        rationale.append("观察周期内累计跌幅较大，资金承接仍需确认。")

    if volume_ratio > 1.5:
        rationale.append("最新成交量明显高于 20 日均量，需关注放量方向。")

    if score >= 2:
        return "bullish", rationale
    if score <= -2:
        return "bearish", rationale
    return "neutral", rationale


def _sma(values: list[float], window: int) -> float:
    if len(values) < window:
        return mean(values)
    return mean(values[-window:])


def _rsi(values: list[float], window: int) -> float:
    if len(values) <= window:
        return 50.0

    gains: list[float] = []
    losses: list[float] = []
    for current, previous in zip(values[-window:], values[-window - 1 : -1], strict=True):
        change = current - previous
        gains.append(max(change, 0.0))
        losses.append(abs(min(change, 0.0)))

    avg_gain = mean(gains)
    avg_loss = mean(losses)
    if avg_loss == 0:
        return 100.0
    relative_strength = avg_gain / avg_loss
    return 100 - (100 / (1 + relative_strength))


def _pct_change(start: float, end: float) -> float:
    if start == 0:
        return 0.0
    return ((end - start) / start) * 100
