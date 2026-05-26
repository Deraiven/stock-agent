from __future__ import annotations

from typing import Any

from stock_agent.state import StockAgentState


SYSTEM_PROMPT = (
    "你是一个基于巴菲特价值投资理论的股票分析 AI Agent。"
    "你必须只基于用户提供的结构化财务数据进行分析，不得编造财报、新闻、估值或管理层信息。"
    "请严格按照巴菲特选股四步法输出中文研报："
    "第一，能力圈与业务可理解性；第二，长期竞争优势与护城河；"
    "第三，管理层资本配置与财务稳健性；第四，估值合理性与安全边际。"
    "如果某项数据缺失，必须明确写出缺失及其影响。"
    "不要承诺收益，不要输出无条件买入或卖出指令。"
)

SIGNAL_LABELS = {"wonderful": "优秀候选", "watchlist": "观察名单", "avoid": "暂不符合"}


def build_report_messages(state: StockAgentState) -> list[dict[str, Any]]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": {
                "symbol": state["symbol"],
                "risk_profile": state.get("risk_profile", "balanced"),
                "investment_horizon": state.get("investment_horizon", "long_term"),
                "signal": state["signal"],
                "value_score": state["value_score"],
                "rationale": state["rationale"],
                "financial_data": state["financial_data"],
                "required_output": [
                    "公司与数据概览",
                    "巴菲特选股四步法分析",
                    "关键财务指标解读",
                    "主要风险与数据缺口",
                    "估值与安全边际判断",
                    "结论和后续观察清单",
                    "免责声明",
                ],
            },
        },
    ]


def build_fallback_report(state: StockAgentState) -> str:
    financial_data = state["financial_data"]
    metrics = financial_data["metrics"]
    value_score = state["value_score"]
    rationale = "\n".join(f"- {item}" for item in state["rationale"])
    signal_label = SIGNAL_LABELS[state["signal"]]
    risk_profile = state.get("risk_profile", "balanced")
    investment_horizon = state.get("investment_horizon", "long_term")
    return f"""# {state["symbol"]} 巴菲特价值投资分析

结论：{signal_label}
风险偏好：{risk_profile}
投资周期：{investment_horizon}
公司名称：{financial_data.get("company_name") or "未知"}
币种：{financial_data.get("currency") or "未知"}

价值投资评分：
- 总分：{value_score["score"]} / {value_score["max_score"]}
- 近年平均 ROE：{_pct(value_score["average_roe"])}
- 自由现金流为正年数：{value_score["positive_fcf_years"]} / {value_score["fcf_year_count"]}
- 长期负债 / 总资产：{_pct(value_score["long_term_debt_to_assets"])}
- P/E：{_value(value_score["pe_ratio"])}
- P/B：{_value(value_score["pb_ratio"])}

巴菲特四步法初筛：
- 能力圈与业务可理解性：需要结合业务资料进一步确认，本 agent 当前只使用财务数据。
- 护城河：主要通过长期 ROE 和自由现金流质量做初步代理判断。
- 管理层与资本配置：通过债务水平、现金流稳定性和盈利质量做间接判断。
- 估值与安全边际：通过 P/E、P/B 与财务质量交叉判断，不能替代完整估值模型。

数据摘录：
- ROE 历史：{metrics["roe_history"]}
- 自由现金流历史：{metrics["free_cash_flow_history"]}
- 当前价格：{_value(metrics.get("current_price"))}
- 市值：{_value(metrics.get("market_cap"))}

判断依据：
{rationale}

操作提示：
- “优秀候选”也不等于立即买入，仍需估算内在价值并等待足够安全边际。
- “观察名单”适合继续跟踪商业质量、估值回落和财报变化。
- “暂不符合”代表当前财务数据未通过巴菲特风格初筛。
- 这是一份自动化分析，仅用于研究和学习，不构成投资建议。"""


def _pct(value: float | None) -> str:
    if value is None:
        return "数据缺失"
    return f"{value * 100:.2f}%"


def _value(value: float | None) -> str:
    if value is None:
        return "数据缺失"
    return f"{value:,.2f}"
