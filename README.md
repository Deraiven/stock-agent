# Buffett Stock Agent

一个基于 LangGraph 的“巴菲特价值投资理论”股票分析 AI Agent。它会使用 `yfinance` 获取公司财务数据，计算 ROE、自由现金流、长期负债比例、P/E、P/B 等指标，并按巴菲特选股四步法生成中文研究报告。

> 本项目仅用于研究和学习，不构成投资建议。

## 技术栈

- Python 3.10+
- LangGraph / LangChain
- OpenAI GPT-4o 或 Anthropic Claude 3.5 Sonnet
- yfinance
- Streamlit

## 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

等价的直接安装命令：

```bash
pip install langgraph langchain langchain-openai langchain-anthropic yfinance pandas python-dotenv streamlit pytest
```

复制环境变量模板：

```bash
cp .env.example .env
```

OpenAI 示例：

```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=你的 key
OPENAI_MODEL=gpt-4o
```

Anthropic 示例：

```bash
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=你的 key
ANTHROPIC_MODEL=claude-3-5-sonnet-latest
```

没有 API key 时，应用会使用规则模板生成基础报告。

## 使用 CLI

```bash
stock-agent AAPL
stock-agent MSFT --risk-profile conservative --investment-horizon "5-10 years"
```

也可以直接运行模块：

```bash
python -m stock_agent.cli TSLA
```

## 使用 Streamlit

```bash
streamlit run app.py
```

界面包含：

- 股票代码输入框
- 风险偏好下拉菜单
- 投资周期下拉菜单
- Markdown 研报输出
- 结构化财务数据展开面板

## 代码结构

- `app.py`：Streamlit Web 界面
- `src/stock_agent/data.py`：Data Fetcher，使用 `yfinance` 获取财务数据
- `src/stock_agent/fundamentals.py`：巴菲特风格基础面评分
- `src/stock_agent/prompts.py`：System Prompt、LLM 消息构造、无 API key 时的报告模板
- `src/stock_agent/graph.py`：LangGraph 工作流
- `src/stock_agent/cli.py`：命令行入口
- `docs/prompts.md`：提示词文档

## Data Fetcher 指标

`fetch_financial_data(symbol)` 会尽量获取：

- 最近 3-5 年 ROE
- 自由现金流
- 长期负债 / 总资产
- 当前 P/E
- 当前 P/B
- 当前价格、市值、公司名称、币种

Yahoo Finance 的免费数据对不同市场和公司覆盖不完全。如果数据缺失，Agent 会在报告中明确说明缺口。

## LangGraph 工作流

```mermaid
flowchart LR
    A["START"] --> B["load_financial_data"]
    B --> C["evaluate_value_metrics"]
    C --> D["write_report"]
    D --> E["END"]
```

## 巴菲特选股四步法

Agent 的系统提示词要求模型按以下结构分析：

1. 能力圈与业务可理解性
2. 长期竞争优势与护城河
3. 管理层资本配置与财务稳健性
4. 估值合理性与安全边际

LLM 只能基于传入的结构化财务数据分析，不得编造财报、新闻、估值或管理层信息。
