from __future__ import annotations

from typing import Any

from stock_agent.state import StockAgentState


SYSTEM_PROMPT = (
    "你是谨慎的股票分析 agent。请用中文输出结构化分析，"
    "包括结论、趋势、动量、风险、观察价位和免责声明。"
    "不要承诺收益，不要给出无条件买卖指令。"
)

SIGNAL_LABELS = {"bullish": "偏多", "bearish": "偏空", "neutral": "中性"}


def build_report_messages(state: StockAgentState) -> list[dict[str, Any]]:
    market_rows = state["market_data"]["rows"][-20:]
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": {
                "symbol": state["symbol"],
                "period": state["period"],
                "interval": state["interval"],
                "risk_profile": state.get("risk_profile", "balanced"),
                "signal": state["signal"],
                "indicators": state["indicators"],
                "rationale": state["rationale"],
                "recent_prices": market_rows,
            },
        },
    ]


def build_fallback_report(state: StockAgentState) -> str:
    indicators = state["indicators"]
    rationale = "\n".join(f"- {item}" for item in state["rationale"])
    signal_label = SIGNAL_LABELS[state["signal"]]
    risk_profile = state.get("risk_profile", "balanced")
    return f"""# {state["symbol"]} 股票分析

结论：{signal_label}
风险偏好：{risk_profile}

关键指标：
- 最新收盘价：{indicators["latest_close"]}
- 单日涨跌幅：{indicators["one_day_change_pct"]}%
- 周期涨跌幅：{indicators["period_change_pct"]}%
- MA20 / MA50：{indicators["ma20"]} / {indicators["ma50"]}
- RSI14：{indicators["rsi14"]}
- 距周期高点：{indicators["distance_to_high_pct"]}%
- 距周期低点：{indicators["distance_to_low_pct"]}%
- 最新量能 / 20 日均量：{indicators["volume_ratio_20d"]}x

判断依据：
{rationale}

操作提示：
- 偏多不等于立即买入，优先等待回踩、突破确认或更清晰的风险收益比。
- 偏空时减少追高，关注止损位、财报日期、宏观利率和行业消息。
- 这是一份自动化分析，不构成投资建议。"""
