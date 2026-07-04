# scanner_engine.py

import pandas as pd


SCAN_PRESETS = {
    "strict": {
        "breakout": {
            "trend_min": 58,
            "relative_min": 58,
            "structure_min": 58,
            "momentum_min": 52,
            "distance_min": -3.0,
            "distance_max": 1.5,
            "volume_vs_avg20_min": 0.9,
            "dollar_vol_min": 2_000_000,
        },
        "pullback": {
            "trend_min": 62,
            "relative_min": 52,
            "momentum_min": 45,
            "pullback_min": -12.0,
            "pullback_max": -2.0,
            "dollar_vol_min": 2_000_000,
        },
        "momentum": {
            "trend_min": 65,
            "momentum_min": 60,
            "relative_min": 60,
            "volume_score_min": 40,
            "dollar_vol_min": 2_000_000,
        },
        "weak": {
            "trend_max": 38,
            "relative_max": 38,
            "structure_max": 38,
        },
        "lowvol": {
            "trend_min": 52,
            "structure_min": 52,
            "range_contraction_max": 0.85,
            "distance_min": -5.0,
            "distance_max": 1.5,
            "atr_pct_max": 6.0,
            "dollar_vol_min": 2_000_000,
        },
    },

    "balanced": {
        "breakout": {
            "trend_min": 52,
            "relative_min": 52,
            "structure_min": 52,
            "momentum_min": 48,
            "distance_min": -4.0,
            "distance_max": 2.0,
            "volume_vs_avg20_min": 0.7,
            "dollar_vol_min": 1_000_000,
        },
        "pullback": {
            "trend_min": 58,
            "relative_min": 48,
            "momentum_min": 42,
            "pullback_min": -15.0,
            "pullback_max": -2.0,
            "dollar_vol_min": 1_000_000,
        },
        "momentum": {
            "trend_min": 60,
            "momentum_min": 55,
            "relative_min": 55,
            "volume_score_min": 35,
            "dollar_vol_min": 1_500_000,
        },
        "weak": {
            "trend_max": 42,
            "relative_max": 42,
            "structure_max": 42,
        },
        "lowvol": {
            "trend_min": 48,
            "structure_min": 48,
            "range_contraction_max": 0.95,
            "distance_min": -6.0,
            "distance_max": 2.0,
            "atr_pct_max": 7.0,
            "dollar_vol_min": 1_000_000,
        },
    },

    "aggressive": {
        "breakout": {
            "trend_min": 48,
            "relative_min": 48,
            "structure_min": 48,
            "momentum_min": 45,
            "distance_min": -6.0,
            "distance_max": 3.0,
            "volume_vs_avg20_min": 0.5,
            "dollar_vol_min": 500_000,
        },
        "pullback": {
            "trend_min": 52,
            "relative_min": 42,
            "momentum_min": 38,
            "pullback_min": -18.0,
            "pullback_max": -1.5,
            "dollar_vol_min": 500_000,
        },
        "momentum": {
            "trend_min": 55,
            "momentum_min": 50,
            "relative_min": 50,
            "volume_score_min": 30,
            "dollar_vol_min": 800_000,
        },
        "weak": {
            "trend_max": 45,
            "relative_max": 45,
            "structure_max": 45,
        },
        "lowvol": {
            "trend_min": 45,
            "structure_min": 45,
            "range_contraction_max": 1.05,
            "distance_min": -8.0,
            "distance_max": 3.0,
            "atr_pct_max": 8.0,
            "dollar_vol_min": 500_000,
        },
    },
}


def build_master_scan_table(ranked_df: pd.DataFrame) -> pd.DataFrame:
    if ranked_df is None or ranked_df.empty:
        return pd.DataFrame()

    out = ranked_df.copy()

    required_defaults = {
        "Final_Score": None,
        "Trend_Score": None,
        "Momentum_Score": None,
        "Volume_Score": None,
        "Relative_Score": None,
        "Structure_Score": None,
        "Risk_Score": None,
        "Setup_Label": None,
        "Structure_State": None,
        "Breakout_Above_20D": False,
        "Distance_To_Breakout_20D_Pct": None,
        "Pullback_From_20D_High_Pct": None,
        "Range_Contraction_Ratio_5_20": None,
        "Volume_vs_Avg_20": None,
        "Avg_Dollar_Volume_20": None,
        "Relative_Return_20D_Pct": None,
        "Relative_Return_50D_Pct": None,
        "RSI_14": None,
        "ROC_20": None,
        "ATR_14_Pct": None,
        "Gap_Pct_From_Prev_Close": None,
    }

    for col, default in required_defaults.items():
        if col not in out.columns:
            out[col] = default

    return out


def get_scan_preset(mode="balanced"):
    mode = (mode or "balanced").lower()
    if mode not in SCAN_PRESETS:
        mode = "balanced"
    return SCAN_PRESETS[mode]


def scan_breakout_candidates(ranked_df: pd.DataFrame, mode="balanced") -> pd.DataFrame:
    df = build_master_scan_table(ranked_df)
    p = get_scan_preset(mode)["breakout"]

    mask = (
        (df["Trend_Score"] >= p["trend_min"]) &
        (df["Relative_Score"] >= p["relative_min"]) &
        (df["Structure_Score"] >= p["structure_min"]) &
        (df["Momentum_Score"] >= p["momentum_min"]) &
        (df["Distance_To_Breakout_20D_Pct"].between(p["distance_min"], p["distance_max"], inclusive="both")) &
        (df["Volume_vs_Avg_20"] >= p["volume_vs_avg20_min"]) &
        (df["Avg_Dollar_Volume_20"] >= p["dollar_vol_min"])
    )

    out = df[mask].copy()
    out["Scanner_Tag"] = f"Breakout_Candidate_{mode}"

    out = out.sort_values(
        by=["Structure_Score", "Relative_Score", "Momentum_Score", "Final_Score"],
        ascending=False
    ).reset_index(drop=True)

    out["Scanner_Rank"] = out.index + 1
    return out


def scan_pullback_candidates(ranked_df: pd.DataFrame, mode="balanced") -> pd.DataFrame:
    df = build_master_scan_table(ranked_df)
    p = get_scan_preset(mode)["pullback"]

    mask = (
        (df["Trend_Score"] >= p["trend_min"]) &
        (df["Relative_Score"] >= p["relative_min"]) &
        (df["Momentum_Score"] >= p["momentum_min"]) &
        (df["Structure_State"].isin(["Bullish_Break", "Range"])) &
        (df["Pullback_From_20D_High_Pct"].between(p["pullback_min"], p["pullback_max"], inclusive="both")) &
        (df["Breakout_Above_20D"] == False) &
        (df["Avg_Dollar_Volume_20"] >= p["dollar_vol_min"])
    )

    out = df[mask].copy()
    out["Scanner_Tag"] = f"Pullback_Candidate_{mode}"

    out = out.sort_values(
        by=["Trend_Score", "Relative_Score", "Final_Score"],
        ascending=False
    ).reset_index(drop=True)

    out["Scanner_Rank"] = out.index + 1
    return out


def scan_momentum_leaders(ranked_df: pd.DataFrame, mode="balanced") -> pd.DataFrame:
    df = build_master_scan_table(ranked_df)
    p = get_scan_preset(mode)["momentum"]

    mask = (
        (df["Trend_Score"] >= p["trend_min"]) &
        (df["Momentum_Score"] >= p["momentum_min"]) &
        (df["Relative_Score"] >= p["relative_min"]) &
        (df["Volume_Score"] >= p["volume_score_min"]) &
        (df["Avg_Dollar_Volume_20"] >= p["dollar_vol_min"])
    )

    out = df[mask].copy()
    out["Scanner_Tag"] = f"Momentum_Leader_{mode}"

    out = out.sort_values(
        by=["Final_Score", "Relative_Score", "Momentum_Score"],
        ascending=False
    ).reset_index(drop=True)

    out["Scanner_Rank"] = out.index + 1
    return out


def scan_weak_breakdowns(ranked_df: pd.DataFrame, mode="balanced") -> pd.DataFrame:
    df = build_master_scan_table(ranked_df)
    p = get_scan_preset(mode)["weak"]

    mask = (
        (df["Trend_Score"] < p["trend_max"]) &
        (df["Relative_Score"] < p["relative_max"]) &
        (df["Structure_Score"] < p["structure_max"]) &
        (df["Structure_State"] == "Bearish_Break")
    )

    out = df[mask].copy()
    out["Scanner_Tag"] = f"Weak_Breakdown_{mode}"

    out = out.sort_values(
        by=["Final_Score", "Relative_Score", "Trend_Score"],
        ascending=True
    ).reset_index(drop=True)

    out["Scanner_Rank"] = out.index + 1
    return out


def scan_low_vol_contraction(ranked_df: pd.DataFrame, mode="balanced") -> pd.DataFrame:
    df = build_master_scan_table(ranked_df)
    p = get_scan_preset(mode)["lowvol"]

    mask = (
        (df["Trend_Score"] >= p["trend_min"]) &
        (df["Structure_Score"] >= p["structure_min"]) &
        (df["Range_Contraction_Ratio_5_20"] <= p["range_contraction_max"]) &
        (df["Distance_To_Breakout_20D_Pct"].between(p["distance_min"], p["distance_max"], inclusive="both")) &
        (df["ATR_14_Pct"] <= p["atr_pct_max"]) &
        (df["Avg_Dollar_Volume_20"] >= p["dollar_vol_min"])
    )

    out = df[mask].copy()
    out["Scanner_Tag"] = f"LowVol_Contraction_{mode}"

    out = out.sort_values(
        by=["Range_Contraction_Ratio_5_20", "Structure_Score", "Final_Score"],
        ascending=[True, False, False]
    ).reset_index(drop=True)

    out["Scanner_Rank"] = out.index + 1
    return out


def build_all_scans(ranked_df: pd.DataFrame, mode="balanced") -> dict:
    return {
        "breakout_candidates": scan_breakout_candidates(ranked_df, mode=mode),
        "pullback_candidates": scan_pullback_candidates(ranked_df, mode=mode),
        "momentum_leaders": scan_momentum_leaders(ranked_df, mode=mode),
        "weak_breakdowns": scan_weak_breakdowns(ranked_df, mode=mode),
        "low_vol_contraction": scan_low_vol_contraction(ranked_df, mode=mode),
    }
