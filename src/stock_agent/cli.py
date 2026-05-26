from __future__ import annotations

import argparse
import os

from dotenv import load_dotenv

from stock_agent.graph import build_stock_agent


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Analyze a stock with a LangGraph agent.")
    parser.add_argument("symbol", help="Ticker symbol, e.g. AAPL, MSFT, TSLA, 0700.HK")
    parser.add_argument("--period", default=os.getenv("STOCK_AGENT_DEFAULT_PERIOD", "6mo"))
    parser.add_argument("--interval", default=os.getenv("STOCK_AGENT_DEFAULT_INTERVAL", "1d"))
    parser.add_argument(
        "--risk-profile",
        default="balanced",
        choices=["conservative", "balanced", "aggressive"],
        help="Investor risk profile used when writing the final report.",
    )
    args = parser.parse_args()

    agent = build_stock_agent()
    result = agent.invoke(
        {
            "symbol": args.symbol,
            "period": args.period,
            "interval": args.interval,
            "risk_profile": args.risk_profile,
        }
    )
    print(result["report"])


if __name__ == "__main__":
    main()
