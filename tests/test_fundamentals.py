from stock_agent.fundamentals import evaluate_buffett_metrics


def test_evaluate_buffett_metrics_marks_high_quality_business():
    financial_data = {
        "metrics": {
            "roe_history": [{"roe": 0.22}, {"roe": 0.20}, {"roe": 0.18}],
            "free_cash_flow_history": [
                {"free_cash_flow": 10_000.0},
                {"free_cash_flow": 9_000.0},
                {"free_cash_flow": 8_000.0},
            ],
            "long_term_debt_to_assets": 0.12,
            "pe_ratio": 22.0,
            "pb_ratio": 4.0,
        }
    }

    value_score, signal, rationale = evaluate_buffett_metrics(financial_data)

    assert signal == "wonderful"
    assert value_score["score"] >= 6
    assert rationale


def test_evaluate_buffett_metrics_flags_weak_business():
    financial_data = {
        "metrics": {
            "roe_history": [{"roe": 0.04}, {"roe": 0.03}],
            "free_cash_flow_history": [{"free_cash_flow": -1_000.0}, {"free_cash_flow": 500.0}],
            "long_term_debt_to_assets": 0.75,
            "pe_ratio": 55.0,
            "pb_ratio": 12.0,
        }
    }

    value_score, signal, rationale = evaluate_buffett_metrics(financial_data)

    assert signal == "avoid"
    assert value_score["score"] < 3
    assert rationale
