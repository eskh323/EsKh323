# report_exporter.py

from pathlib import Path
import json
import pandas as pd


OUTPUT_DIR = Path("outputs")


def ensure_output_dir():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR


def export_ranked_csv(ranked_df: pd.DataFrame, filename: str = "ranked_stocks.csv") -> str:
    out_dir = ensure_output_dir()
    path = out_dir / filename
    ranked_df.to_csv(path, index=False, encoding="utf-8-sig")
    return str(path)


def export_ranked_json(ranked_df: pd.DataFrame, filename: str = "ranked_stocks.json") -> str:
    out_dir = ensure_output_dir()
    path = out_dir / filename

    records = ranked_df.copy()

    if "Date" in records.columns:
        records["Date"] = records["Date"].astype(str)

    data = records.to_dict(orient="records")

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return str(path)


def build_market_summary(ranked_df: pd.DataFrame) -> dict:
    summary = {
        "total_stocks": int(len(ranked_df)),
        "avg_final_score": float(ranked_df["Final_Score"].mean()) if "Final_Score" in ranked_df.columns else None,
        "avg_trend_score": float(ranked_df["Trend_Score"].mean()) if "Trend_Score" in ranked_df.columns else None,
        "avg_momentum_score": float(ranked_df["Momentum_Score"].mean()) if "Momentum_Score" in ranked_df.columns else None,
        "avg_relative_score": float(ranked_df["Relative_Score"].mean()) if "Relative_Score" in ranked_df.columns else None,
        "avg_structure_score": float(ranked_df["Structure_Score"].mean()) if "Structure_Score" in ranked_df.columns else None,
        "avg_risk_score": float(ranked_df["Risk_Score"].mean()) if "Risk_Score" in ranked_df.columns else None,
        "setup_distribution": ranked_df["Setup_Label"].value_counts(dropna=False).to_dict()
        if "Setup_Label" in ranked_df.columns else {}
    }

    return summary


def export_market_summary_json(summary: dict, filename: str = "market_summary.json") -> str:
    out_dir = ensure_output_dir()
    path = out_dir / filename

    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    return str(path)


def export_top_list(ranked_df: pd.DataFrame, top_n: int = 20, filename: str = "top_20.csv") -> str:
    out_dir = ensure_output_dir()
    path = out_dir / filename
    ranked_df.head(top_n).to_csv(path, index=False, encoding="utf-8-sig")
    return str(path)


def export_bottom_list(ranked_df: pd.DataFrame, bottom_n: int = 10, filename: str = "bottom_10.csv") -> str:
    out_dir = ensure_output_dir()
    path = out_dir / filename
    ranked_df.tail(bottom_n).to_csv(path, index=False, encoding="utf-8-sig")
    return str(path)


def export_watchlists(ranked_df: pd.DataFrame):
    out_dir = ensure_output_dir()

    leader_df = ranked_df[ranked_df["Setup_Label"] == "Leader"].copy() if "Setup_Label" in ranked_df.columns else pd.DataFrame()
    uptrend_df = ranked_df[ranked_df["Setup_Label"] == "Uptrend"].copy() if "Setup_Label" in ranked_df.columns else pd.DataFrame()
    breakout_df = ranked_df[ranked_df["Setup_Label"] == "Breakout_Watch"].copy() if "Setup_Label" in ranked_df.columns else pd.DataFrame()
    weak_df = ranked_df[ranked_df["Setup_Label"] == "Weak"].copy() if "Setup_Label" in ranked_df.columns else pd.DataFrame()

    paths = {}

    leader_path = out_dir / "watchlist_leaders.csv"
    uptrend_path = out_dir / "watchlist_uptrends.csv"
    breakout_path = out_dir / "watchlist_breakouts.csv"
    weak_path = out_dir / "watchlist_weak.csv"

    leader_df.to_csv(leader_path, index=False, encoding="utf-8-sig")
    uptrend_df.to_csv(uptrend_path, index=False, encoding="utf-8-sig")
    breakout_df.to_csv(breakout_path, index=False, encoding="utf-8-sig")
    weak_df.to_csv(weak_path, index=False, encoding="utf-8-sig")

    paths["leaders"] = str(leader_path)
    paths["uptrends"] = str(uptrend_path)
    paths["breakouts"] = str(breakout_path)
    paths["weak"] = str(weak_path)

    return paths
