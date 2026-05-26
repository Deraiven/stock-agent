from stock_agent.indicators import classify_signal, compute_indicators


def test_compute_indicators_for_uptrend():
    rows = [
        {"date": f"2026-01-{day:02d}", "close": float(day), "volume": 1000.0 + day}
        for day in range(1, 61)
    ]

    indicators = compute_indicators(rows)

    assert indicators["latest_close"] == 60.0
    assert indicators["ma20"] == 50.5
    assert indicators["ma50"] == 35.5
    assert indicators["period_change_pct"] > 0


def test_classify_signal_for_weak_trend():
    signal, rationale = classify_signal(
        {
            "latest_close": 80,
            "ma20": 90,
            "ma50": 100,
            "rsi14": 40,
            "period_change_pct": -20,
            "volume_ratio_20d": 1,
        }
    )

    assert signal == "bearish"
    assert rationale
