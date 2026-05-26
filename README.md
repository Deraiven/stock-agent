# LangGraph Stock Agent

一个使用 LangGraph 编排的股票分析 agent。它会抓取行情、计算技术指标、给出多空信号，并生成中文分析报告。

> 仅用于研究和学习，不构成投资建议。

## 功能

- 使用 `StateGraph` 构建三步工作流：抓取行情、计算指标、生成报告
- 默认通过 `yfinance` 获取股票历史数据
- 计算 MA20、MA50、RSI14、周期涨跌幅、量能比等指标
- 没有 `OPENAI_API_KEY` 时使用规则模板生成报告
- 有 `OPENAI_API_KEY` 时使用 OpenAI 模型生成更自然的中文分析

## 安装

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

如需 LLM 报告，在 `.env` 中填入：

```bash
OPENAI_API_KEY=你的 key
OPENAI_MODEL=gpt-4.1-mini
```

## 使用

```bash
stock-agent AAPL
stock-agent MSFT --period 1y --risk-profile conservative
stock-agent 0700.HK --period 6mo --interval 1d
```

也可以直接运行模块：

```bash
python -m stock_agent.cli TSLA --period 3mo
```

## 代码结构

- `src/stock_agent/graph.py`：LangGraph 编排和报告生成
- `src/stock_agent/data.py`：行情数据获取
- `src/stock_agent/indicators.py`：技术指标和多空信号
- `src/stock_agent/cli.py`：命令行入口
- `tests/test_indicators.py`：指标计算测试

## 工作流

```mermaid
flowchart LR
    A["START"] --> B["load_market_data"]
    B --> C["analyze_indicators"]
    C --> D["write_report"]
    D --> E["END"]
```

## 后续可扩展

- 增加基本面数据源，例如财报、估值、盈利预期
- 增加新闻和公告节点
- 使用 LangGraph checkpoint 保存分析历史
- 为 A 股接入东方财富、Tushare 或 AkShare 数据源
