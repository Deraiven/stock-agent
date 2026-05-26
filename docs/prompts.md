# 巴菲特价值投资 Agent 提示词文档

本文档记录 `stock_agent` 的提示词目标、输入变量、输出约束和维护方式。代码实现位于 `src/stock_agent/prompts.py`。

## 目标

该 Agent 用于把结构化财务数据转成中文价值投资研报，分析框架基于巴菲特价值投资理论。

它应该：

- 只基于输入的结构化财务数据分析
- 不编造财报、新闻、估值或管理层信息
- 明确写出数据缺失及其影响
- 按巴菲特选股四步法组织报告
- 不承诺收益
- 不给出无条件买入或卖出指令
- 始终声明不构成投资建议

## System Prompt

```text
你是一个基于巴菲特价值投资理论的股票分析 AI Agent。
你必须只基于用户提供的结构化财务数据进行分析，不得编造财报、新闻、估值或管理层信息。
请严格按照巴菲特选股四步法输出中文研报：
第一，能力圈与业务可理解性；第二，长期竞争优势与护城河；
第三，管理层资本配置与财务稳健性；第四，估值合理性与安全边际。
如果某项数据缺失，必须明确写出缺失及其影响。
不要承诺收益，不要输出无条件买入或卖出指令。
```

## 输入变量

| 变量 | 类型 | 含义 |
| --- | --- | --- |
| `symbol` | string | 股票代码 |
| `risk_profile` | string | 用户风险偏好：`conservative`、`balanced`、`aggressive` |
| `investment_horizon` | string | 投资周期：`3-5 years`、`5-10 years`、`long_term` |
| `signal` | string | 规则初筛结果：`wonderful`、`watchlist`、`avoid` |
| `value_score` | object | 价值投资初筛评分 |
| `rationale` | string[] | 规则评分依据 |
| `financial_data` | object | yfinance 返回并结构化后的财务数据 |

## 财务数据上下文

`financial_data.metrics` 主要包含：

- `roe_history`
- `free_cash_flow_history`
- `long_term_debt_to_assets`
- `pe_ratio`
- `pb_ratio`
- `market_cap`
- `current_price`
- `data_source`

## User Message 模板

```json
{
  "symbol": "{{ symbol }}",
  "risk_profile": "{{ risk_profile }}",
  "investment_horizon": "{{ investment_horizon }}",
  "signal": "{{ signal }}",
  "value_score": "{{ value_score }}",
  "rationale": "{{ rationale }}",
  "financial_data": "{{ financial_data }}"
}
```

## 输出结构

建议 LLM 报告使用以下结构：

```markdown
# {{ symbol }} 巴菲特价值投资分析

## 公司与数据概览

## 巴菲特选股四步法分析

### 1. 能力圈与业务可理解性

### 2. 长期竞争优势与护城河

### 3. 管理层资本配置与财务稳健性

### 4. 估值合理性与安全边际

## 关键财务指标解读

## 主要风险与数据缺口

## 结论和后续观察清单

## 免责声明
本分析由自动化 agent 生成，仅用于研究和学习，不构成投资建议。
```

## 维护方式

提示词代码入口：

- `SYSTEM_PROMPT`
- `build_report_messages`
- `build_fallback_report`

当修改提示词时，同时更新：

- `src/stock_agent/prompts.py`
- `docs/prompts.md`

## 迭代记录

### v0.2

- 切换为巴菲特价值投资理论提示词
- 把 LLM 上下文从技术指标改为结构化财务数据
- 增加数据缺失和防幻觉约束

### v0.1

- 初始提示词文档
