from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from stock_agent.data import fetch_financial_data
from stock_agent.fundamentals import evaluate_buffett_metrics
from stock_agent.prompts import build_fallback_report, build_report_messages
from stock_agent.state import StockAgentState


def build_stock_agent():
    graph = StateGraph(StockAgentState)
    graph.add_node("load_financial_data", load_financial_data)
    graph.add_node("evaluate_value_metrics", evaluate_value_metrics)
    graph.add_node("write_report", write_report)

    graph.add_edge(START, "load_financial_data")
    graph.add_edge("load_financial_data", "evaluate_value_metrics")
    graph.add_edge("evaluate_value_metrics", "write_report")
    graph.add_edge("write_report", END)
    return graph.compile()


def load_financial_data(state: StockAgentState) -> StockAgentState:
    snapshot = fetch_financial_data(state["symbol"])
    return {"symbol": snapshot.symbol, "financial_data": snapshot.as_dict()}


def evaluate_value_metrics(state: StockAgentState) -> StockAgentState:
    value_score, signal, rationale = evaluate_buffett_metrics(state["financial_data"])
    return {"value_score": value_score, "signal": signal, "rationale": rationale}


def write_report(state: StockAgentState) -> StockAgentState:
    load_dotenv()
    if _has_llm_credentials():
        return {"report": _llm_report(state)}
    return {"report": build_fallback_report(state)}


def _llm_report(state: StockAgentState) -> str:
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    if provider == "anthropic":
        model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
        llm = ChatAnthropic(model=model, temperature=0.2)
    else:
        model = os.getenv("OPENAI_MODEL", "gpt-4o")
        llm = ChatOpenAI(model=model, temperature=0.2)
    response = llm.invoke(build_report_messages(state))
    return str(response.content)


def _has_llm_credentials() -> bool:
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    if provider == "anthropic":
        return bool(os.getenv("ANTHROPIC_API_KEY"))
    return bool(os.getenv("OPENAI_API_KEY"))
