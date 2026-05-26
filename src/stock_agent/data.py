from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
import yfinance as yf


@dataclass(frozen=True)
class FinancialSnapshot:
    symbol: str
    company_name: str | None
    currency: str | None
    metrics: dict[str, Any]

    def as_dict(self) -> dict[str, object]:
        return {
            "symbol": self.symbol,
            "company_name": self.company_name,
            "currency": self.currency,
            "metrics": self.metrics,
        }


def fetch_financial_data(symbol: str, years: int = 5) -> FinancialSnapshot:
    """Fetch Buffett-style fundamental metrics from Yahoo Finance."""
    normalized = symbol.strip().upper()
    if not normalized:
        raise ValueError("symbol cannot be empty")

    ticker = yf.Ticker(normalized)
    info = ticker.info or {}
    financials = ticker.financials
    balance_sheet = ticker.balance_sheet
    cashflow = ticker.cashflow

    metrics = {
        "roe_history": _roe_history(financials, balance_sheet, years),
        "free_cash_flow_history": _free_cash_flow_history(cashflow, years),
        "long_term_debt_to_assets": _long_term_debt_to_assets(balance_sheet),
        "pe_ratio": _safe_float(info.get("trailingPE") or info.get("forwardPE")),
        "pb_ratio": _safe_float(info.get("priceToBook")),
        "market_cap": _safe_float(info.get("marketCap")),
        "current_price": _safe_float(info.get("currentPrice") or info.get("regularMarketPrice")),
        "data_source": "yfinance",
    }

    if not metrics["roe_history"] and not metrics["free_cash_flow_history"]:
        raise ValueError(f"no usable financial statement data returned for {normalized}")

    return FinancialSnapshot(
        symbol=normalized,
        company_name=info.get("longName") or info.get("shortName"),
        currency=info.get("financialCurrency") or info.get("currency"),
        metrics=metrics,
    )


def _roe_history(financials: pd.DataFrame, balance_sheet: pd.DataFrame, years: int) -> list[dict[str, Any]]:
    net_income = _series_for(financials, ["Net Income", "Net Income Common Stockholders"])
    equity = _series_for(balance_sheet, ["Stockholders Equity", "Total Stockholder Equity", "Common Stock Equity"])
    if net_income is None or equity is None:
        return []

    rows: list[dict[str, Any]] = []
    for period in list(net_income.index)[:years]:
        income = _safe_float(net_income.get(period))
        shareholder_equity = _safe_float(equity.get(period))
        roe = income / shareholder_equity if income is not None and shareholder_equity else None
        rows.append(
            {
                "year": _period_label(period),
                "net_income": income,
                "shareholders_equity": shareholder_equity,
                "roe": _round_optional(roe),
            }
        )
    return rows


def _free_cash_flow_history(cashflow: pd.DataFrame, years: int) -> list[dict[str, Any]]:
    free_cash_flow = _series_for(cashflow, ["Free Cash Flow"])
    operating_cash_flow = _series_for(cashflow, ["Operating Cash Flow", "Total Cash From Operating Activities"])
    capital_expenditure = _series_for(cashflow, ["Capital Expenditure", "Capital Expenditures"])
    if free_cash_flow is None and (operating_cash_flow is None or capital_expenditure is None):
        return []

    source_series = free_cash_flow if free_cash_flow is not None else operating_cash_flow
    periods = list(source_series.index)[:years]
    rows: list[dict[str, Any]] = []
    for period in periods:
        direct_fcf = _safe_float(free_cash_flow.get(period)) if free_cash_flow is not None else None
        operating = _safe_float(operating_cash_flow.get(period)) if operating_cash_flow is not None else None
        capex = _safe_float(capital_expenditure.get(period)) if capital_expenditure is not None else None
        calculated_fcf = operating + capex if operating is not None and capex is not None else None
        rows.append(
            {
                "year": _period_label(period),
                "free_cash_flow": direct_fcf if direct_fcf is not None else calculated_fcf,
                "operating_cash_flow": operating,
                "capital_expenditure": capex,
            }
        )
    return rows


def _long_term_debt_to_assets(balance_sheet: pd.DataFrame) -> float | None:
    long_term_debt = _series_for(balance_sheet, ["Long Term Debt", "Long Term Debt And Capital Lease Obligation"])
    total_assets = _series_for(balance_sheet, ["Total Assets"])
    if long_term_debt is None or total_assets is None:
        return None
    debt = _safe_float(long_term_debt.iloc[0])
    assets = _safe_float(total_assets.iloc[0])
    if debt is None or not assets:
        return None
    return round(debt / assets, 4)


def _series_for(frame: pd.DataFrame, labels: list[str]) -> pd.Series | None:
    if frame is None or frame.empty:
        return None
    for label in labels:
        if label in frame.index:
            series = frame.loc[label].dropna()
            series = series.sort_index(ascending=False)
            return series
    return None


def _period_label(period: Any) -> str:
    if hasattr(period, "strftime"):
        return period.strftime("%Y")
    return str(period)


def _safe_float(value: Any) -> float | None:
    if value is None or pd.isna(value):
        return None
    return float(value)


def _round_optional(value: float | None) -> float | None:
    if value is None:
        return None
    return round(value, 4)
