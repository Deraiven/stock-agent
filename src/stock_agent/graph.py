from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from stock_agent.data import fetch_price_history
from stock_agent.indicators import classify_signal, compute_indicators
from stock_agent.prompts import build_fallback_report, build_report_messages
from stock_agent.state import StockAgentState


def build_stock_agent():
    graph = StateGraph(StockAgentState)
    graph.add_node("load_market_data", load_market_data)
    graph.add_node("analyze_indicators", analyze_indicators)
    graph.add_node("write_report", write_report)

    graph.add_edge(START, "load_market_data")
    graph.add_edge("load_market_data", "analyze_indicators")
    graph.add_edge("analyze_indicators", "write_report")
    graph.add_edge("write_report", END)
    return graph.compile()


def load_market_data(state: StockAgentState) -> StockAgentState:
    period = state.get("period", "6mo")
    interval = state.get("interval", "1d")
    snapshot = fetch_price_history(state["symbol"], period=period, interval=interval)
    return {"symbol": snapshot.symbol, "period": period, "interval": interval, "market_data": snapshot.as_dict()}


def analyze_indicators(state: StockAgentState) -> StockAgentState:
    rows = state["market_data"]["rows"]
    indicators = compute_indicators(rows)
    signal, rationale = classify_signal(indicators)
    return {"indicators": indicators, "signal": signal, "rationale": rationale}


def write_report(state: StockAgentState) -> StockAgentState:
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        return {"report": _llm_report(state)}
    return {"report": _fallback_report(state)}


def _llm_report(state: StockAgentState) -> str:
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    llm = ChatOpenAI(model=model, temperature=0.2)
    response = llm.invoke(build_report_messages(state))
    return str(response.content)


def _fallback_report(state: StockAgentState) -> str:
    return build_fallback_report(state)
