from __future__ import annotations

from typing import Any

from stock_agent.state import Signal


def evaluate_buffett_metrics(financial_data: dict[str, Any]) -> tuple[dict[str, Any], Signal, list[str]]:
    metrics = financial_data["metrics"]
    roe_values = [item["roe"] for item in metrics["roe_history"] if item.get("roe") is not None]
    fcf_values = [item["free_cash_flow"] for item in metrics["free_cash_flow_history"] if item.get("free_cash_flow") is not None]
    debt_ratio = metrics.get("long_term_debt_to_assets")
    pe_ratio = metrics.get("pe_ratio")
    pb_ratio = metrics.get("pb_ratio")

    score = 0
    rationale: list[str] = []

    avg_roe = _average(roe_values)
    positive_fcf_years = sum(1 for value in fcf_values if value > 0)
    fcf_consistency = positive_fcf_years / len(fcf_values) if fcf_values else None

    if avg_roe is not None and avg_roe >= 0.15:
        score += 2
        rationale.append("ROE 长期均值高于 15%，体现较强股东资本回报能力。")
    elif avg_roe is not None and avg_roe >= 0.10:
        score += 1
        rationale.append("ROE 长期均值处于可接受区间，但距离优秀企业仍有差距。")
    else:
        score -= 1
        rationale.append("ROE 长期表现不足或数据缺失，护城河质量需要谨慎确认。")

    if fcf_consistency is not None and fcf_consistency >= 0.8:
        score += 2
        rationale.append("自由现金流多年为正，企业把利润转化为现金的能力较好。")
    elif fcf_consistency is not None and fcf_consistency >= 0.5:
        score += 1
        rationale.append("自由现金流大致稳定，但仍需观察资本开支和周期波动。")
    else:
        score -= 1
        rationale.append("自由现金流稳定性不足，内在价值估算需要更高安全边际。")

    if debt_ratio is not None and debt_ratio <= 0.25:
        score += 2
        rationale.append("长期负债占总资产比例较低，财务结构较稳健。")
    elif debt_ratio is not None and debt_ratio <= 0.50:
        score += 1
        rationale.append("长期负债比例可控，但利率和再融资环境仍需跟踪。")
    else:
        score -= 1
        rationale.append("长期负债比例偏高或数据缺失，抗风险能力需要打折。")

    if pe_ratio is not None and pe_ratio <= 25:
        score += 1
        rationale.append("P/E 未明显进入极端高估区间。")
    elif pe_ratio is not None and pe_ratio > 40:
        score -= 1
        rationale.append("P/E 偏高，对未来增长和安全边际要求更苛刻。")

    if pb_ratio is not None and pb_ratio <= 5:
        score += 1
        rationale.append("P/B 相对克制，估值没有完全脱离账面资本基础。")
    elif pb_ratio is not None and pb_ratio > 10:
        score -= 1
        rationale.append("P/B 较高，需要非常强的无形资产和盈利质量支撑。")

    signal: Signal
    if score >= 6:
        signal = "wonderful"
    elif score >= 3:
        signal = "watchlist"
    else:
        signal = "avoid"

    value_score = {
        "score": score,
        "max_score": 8,
        "average_roe": _round_optional(avg_roe),
        "positive_fcf_years": positive_fcf_years,
        "fcf_year_count": len(fcf_values),
        "fcf_consistency": _round_optional(fcf_consistency),
        "long_term_debt_to_assets": _round_optional(debt_ratio),
        "pe_ratio": _round_optional(pe_ratio),
        "pb_ratio": _round_optional(pb_ratio),
    }
    return value_score, signal, rationale


def _average(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)


def _round_optional(value: float | None) -> float | None:
    if value is None:
        return None
    return round(value, 4)
