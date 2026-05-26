from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import yfinance as yf


@dataclass(frozen=True)
class MarketSnapshot:
    symbol: str
    rows: list[dict[str, float | str]]

    def as_dict(self) -> dict[str, object]:
        return {"symbol": self.symbol, "rows": self.rows}


def fetch_price_history(symbol: str, period: str = "6mo", interval: str = "1d") -> MarketSnapshot:
    """Fetch historical OHLCV data from Yahoo Finance through yfinance."""
    normalized = symbol.strip().upper()
    if not normalized:
        raise ValueError("symbol cannot be empty")

    frame = yf.download(
        normalized,
        period=period,
        interval=interval,
        auto_adjust=True,
        progress=False,
        threads=False,
    )
    if frame.empty:
        raise ValueError(f"no market data returned for {normalized}")

    frame = _flatten_columns(frame).dropna().tail(260)
    rows = _frame_to_rows(frame)
    if len(rows) < 30:
        raise ValueError(f"not enough market data for {normalized}; got {len(rows)} rows")
    return MarketSnapshot(symbol=normalized, rows=rows)


def _flatten_columns(frame: pd.DataFrame) -> pd.DataFrame:
    if isinstance(frame.columns, pd.MultiIndex):
        frame = frame.copy()
        frame.columns = [column[0] for column in frame.columns]
    return frame


def _frame_to_rows(frame: pd.DataFrame) -> list[dict[str, float | str]]:
    rows: list[dict[str, float | str]] = []
    for index, row in frame.iterrows():
        rows.append(
            {
                "date": index.strftime("%Y-%m-%d"),
                "open": round(float(row["Open"]), 4),
                "high": round(float(row["High"]), 4),
                "low": round(float(row["Low"]), 4),
                "close": round(float(row["Close"]), 4),
                "volume": float(row["Volume"]),
            }
        )
    return rows
