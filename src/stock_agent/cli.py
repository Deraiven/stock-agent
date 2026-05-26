from __future__ import annotations

import argparse

from dotenv import load_dotenv

from stock_agent.graph import build_stock_agent


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Analyze a stock with a Buffett-style LangGraph agent.")
    parser.add_argument("symbol", help="Ticker symbol, e.g. AAPL, MSFT, TSLA, 0700.HK")
    parser.add_argument(
        "--risk-profile",
        default="balanced",
        choices=["conservative", "balanced", "aggressive"],
        help="Investor risk profile used when writing the final report.",
    )
    parser.add_argument(
        "--investment-horizon",
        default="long_term",
        choices=["3-5 years", "5-10 years", "long_term"],
        help="Investment horizon used in the final report.",
    )
    args = parser.parse_args()

    agent = build_stock_agent()
    result = agent.invoke(
        {
            "symbol": args.symbol,
            "risk_profile": args.risk_profile,
            "investment_horizon": args.investment_horizon,
        }
    )
    print(result["report"])


if __name__ == "__main__":
    main()
