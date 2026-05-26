from __future__ import annotations

from typing import Any, Literal, TypedDict


Signal = Literal["bullish", "bearish", "neutral"]


class StockAgentState(TypedDict, total=False):
    symbol: str
    period: str
    interval: str
    risk_profile: str
    market_data: dict[str, Any]
    indicators: dict[str, Any]
    signal: Signal
    rationale: list[str]
    report: str
    error: str
