from __future__ import annotations

from typing import Any, Literal, TypedDict


Signal = Literal["wonderful", "watchlist", "avoid"]


class StockAgentState(TypedDict, total=False):
    symbol: str
    risk_profile: str
    investment_horizon: str
    financial_data: dict[str, Any]
    value_score: dict[str, Any]
    signal: Signal
    rationale: list[str]
    report: str
    error: str
