from __future__ import annotations

from dotenv import load_dotenv
import streamlit as st

from stock_agent.graph import build_stock_agent


load_dotenv()

st.set_page_config(page_title="Buffett Stock Agent", layout="wide")
st.title("巴菲特价值投资股票分析 Agent")

with st.sidebar:
    st.header("分析参数")
    risk_profile = st.selectbox("风险偏好", ["conservative", "balanced", "aggressive"], index=1)
    investment_horizon = st.selectbox("投资周期", ["3-5 years", "5-10 years", "long_term"], index=2)

symbol = st.text_input("股票代码", value="AAPL", placeholder="例如 AAPL、MSFT、0700.HK")
analyze = st.button("开始分析", type="primary")

if analyze:
    if not symbol.strip():
        st.warning("请输入股票代码。")
    else:
        with st.spinner("正在获取财务数据并生成价值投资研报..."):
            try:
                agent = build_stock_agent()
                result = agent.invoke(
                    {
                        "symbol": symbol,
                        "risk_profile": risk_profile,
                        "investment_horizon": investment_horizon,
                    }
                )
                st.markdown(result["report"])
                with st.expander("查看结构化财务数据"):
                    st.json(result.get("financial_data", {}))
            except Exception as exc:
                st.error(f"分析失败：{exc}")

st.caption("本工具仅用于研究和学习，不构成投资建议。")
