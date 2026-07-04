# rank_engine.py

import pandas as pd

from scoring_utils import (
    safe_value,
    bool_score,
    bounded_score,
    inverse_bounded_score,
    average_ignore_none,
    clamp_score_0_100
)


def weighted_average(pairs):
    valid = [(value, weight) for value, weight in pairs if value is not None and not pd.isna(value)]
    if not valid:
        return None

    total_weight = sum(weight for _, weight in valid)
    if total_weight == 0:
        return None

    weighted_sum = sum(value * weight for value, weight in valid)
    return weighted_sum / total_weight


def score_trend(row):
    parts = [
        bool_score(safe_value(row, "Trend_Above_SMA_20", False), 1, 0),
        bool_score(safe_value(row, "Trend_Above_SMA_50", False), 1, 0),
        bool_score(safe_value(row, "Trend_Above_SMA_150", False), 1, 0),
        bool_score(safe_value(row, "Trend_Above_SMA_200", False), 1, 0),
        bool_score(safe_value(row, "SMA_50", 0) > safe_value(row, "SMA_200", 0), 1, 0),
        bool_score(safe_value(row, "EMA_21", 0) > safe_value(row, "EMA_50", 0), 1, 0),
        bounded_score(safe_value(row, "Price_vs_SMA_50_Pct", None), -15, 15, 0, 1),
        bounded_score(safe_value(row, "Price_vs_SMA_200_Pct", None), -25, 25, 0, 1),
    ]

    score = average_ignore_none(parts)
    return clamp_score_0_100(score * 100 if score is not None else None)


def score_momentum(row):
    parts = [
        bounded_score(safe_value(row, "RSI_14", None), 30, 70, 0, 1),
        bounded_score(safe_value(row, "ROC_20", None), -20, 20, 0, 1),
        bounded_score(safe_value(row, "ROC_50", None), -30, 30, 0, 1),
        bounded_score(safe_value(row, "MACD_Hist", None), -2, 2, 0, 1),
        bounded_score(safe_value(row, "Return_20D_Pct", None), -20, 20, 0, 1),
    ]

    score = average_ignore_none(parts)
    return clamp_score_0_100(score * 100 if score is not None else None)


def score_volume(row):
    parts = [
        bounded_score(safe_value(row, "Volume_vs_Avg_20", None), 0.5, 2.0, 0, 1),
        bounded_score(safe_value(row, "Volume_vs_Avg_50", None), 0.5, 2.0, 0, 1),
        bounded_score(safe_value(row, "Avg_Dollar_Volume_20", None), 1_000_000, 100_000_000, 0, 1),
        bounded_score(safe_value(row, "Avg_Dollar_Volume_50", None), 1_000_000, 100_000_000, 0, 1),
    ]

    score = average_ignore_none(parts)
    return clamp_score_0_100(score * 100 if score is not None else None)


def score_relative(row):
    parts = [
        bounded_score(safe_value(row, "RS_Ratio", None), 0.5, 2.0, 0, 1),
        bounded_score(safe_value(row, "Relative_Return_20D_Pct", None), -20, 20, 0, 1),
        bounded_score(safe_value(row, "Relative_Return_50D_Pct", None), -30, 30, 0, 1),
        bounded_score(safe_value(row, "Corr_20", None), -1, 1, 0, 1),
        bounded_score(safe_value(row, "Beta_20", None), -2, 3, 0, 1),
    ]

    score = average_ignore_none(parts)
    return clamp_score_0_100(score * 100 if score is not None else None)


def score_structure(row):
    structure_state = safe_value(row, "Structure_State", "Range")

    state_score = {
        "Bullish_Break": 1.0,
        "Range": 0.5,
        "Bearish_Break": 0.0
    }.get(structure_state, 0.5)

    parts = [
        state_score,
        bool_score(safe_value(row, "Breakout_Above_20D", False), 1, 0),
        inverse_bounded_score(abs(safe_value(row, "Distance_To_Breakout_20D_Pct", None)), 0, 10, 0, 1),
        bounded_score(safe_value(row, "Pullback_From_20D_High_Pct", None), -15, 0, 0, 1),
        inverse_bounded_score(safe_value(row, "Range_Contraction_Ratio_5_20", None), 0.5, 1.5, 0, 1),
    ]

    score = average_ignore_none(parts)
    return clamp_score_0_100(score * 100 if score is not None else None)


def score_risk(row):
    parts = [
        inverse_bounded_score(safe_value(row, "ATR_14_Pct", None), 1, 10, 0, 1),
        inverse_bounded_score(safe_value(row, "BB_Width_20_Pct", None), 5, 40, 0, 1),
        inverse_bounded_score(abs(safe_value(row, "Gap_Pct_From_Prev_Close", None)), 0, 8, 0, 1),
        bounded_score(safe_value(row, "Avg_Dollar_Volume_20", None), 1_000_000, 100_000_000, 0, 1),
    ]

    score = average_ignore_none(parts)
    return clamp_score_0_100(score * 100 if score is not None else None)


def compute_final_score(row):
    trend = score_trend(row)
    momentum = score_momentum(row)
    volume = score_volume(row)
    relative = score_relative(row)
    structure = score_structure(row)
    risk = score_risk(row)

    final_score = weighted_average([
        (trend, 0.25),
        (momentum, 0.20),
        (volume, 0.15),
        (relative, 0.20),
        (structure, 0.15),
        (risk, 0.05),
    ])

    final_score = clamp_score_0_100(final_score)

    return {
        "Trend_Score": trend,
        "Momentum_Score": momentum,
        "Volume_Score": volume,
        "Relative_Score": relative,
        "Structure_Score": structure,
        "Risk_Score": risk,
        "Final_Score": final_score
    }


def classify_setup(row):
    trend = safe_value(row, "Trend_Score", 0)
    relative = safe_value(row, "Relative_Score", 0)
    structure = safe_value(row, "Structure_Score", 0)
    momentum = safe_value(row, "Momentum_Score", 0)

    if trend >= 70 and relative >= 65 and structure >= 60 and momentum >= 60:
        return "Leader"
    if trend >= 60 and momentum >= 55:
        return "Uptrend"
    if structure >= 65 and momentum >= 55:
        return "Breakout_Watch"
    if trend < 40 and structure < 40:
        return "Weak"
    return "Neutral"


def build_ranked_table(stocks_dict):
    rows = []

    for symbol, stock in stocks_dict.items():
        df = stock.daily_df
        if df is None or df.empty:
            continue

        last = df.iloc[-1].copy()

        score_map = compute_final_score(last)
        for k, v in score_map.items():
            last[k] = v

        last["Setup_Label"] = classify_setup(last)
        last["Symbol"] = stock.meta.symbol
        last["Name"] = stock.meta.name
        last["Sector"] = stock.meta.sector

        rows.append(last)

    if not rows:
        return pd.DataFrame()

    ranked = pd.DataFrame(rows)

    ranked = ranked.sort_values(
        by=["Final_Score", "Relative_Score", "Trend_Score"],
        ascending=False
    ).reset_index(drop=True)

    ranked["Rank"] = ranked.index + 1

    preferred_cols = [
        "Rank", "Symbol", "Name", "Sector", "Date", "Close",
        "Final_Score", "Trend_Score", "Momentum_Score", "Volume_Score",
        "Relative_Score", "Structure_Score", "Risk_Score",
        "Setup_Label",
        "RSI_14", "ROC_20", "ATR_14_Pct", "BB_Width_20_Pct",
        "Volume_vs_Avg_20", "Avg_Dollar_Volume_20",
        "Relative_Return_20D_Pct", "Relative_Return_50D_Pct",
        "Corr_20", "Beta_20",
        "Structure_State", "Breakout_Above_20D",
        "Gap_Pct_From_Prev_Close"
    ]

    existing_cols = [c for c in preferred_cols if c in ranked.columns]
    remaining_cols = [c for c in ranked.columns if c not in existing_cols]

    return ranked[existing_cols + remaining_cols]
