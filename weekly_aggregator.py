# weekly_aggregator.py

import pandas as pd
from config import WEEKLY_RULE
from models.domain import StockDataset, MarketDataset


def build_weekly_dataframe(df: pd.DataFrame, rule: str = WEEKLY_RULE) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()

    working = df.copy()

    if "Date" not in working.columns:
        return pd.DataFrame()

    working["Date"] = pd.to_datetime(working["Date"], errors="coerce")
    working = working.dropna(subset=["Date"]).copy()
    working = working.sort_values("Date")
    working = working.set_index("Date")

    weekly = working.resample(rule).agg({
        "Open": "first",
        "High": "max",
        "Low": "min",
        "Close": "last",
        "Volume": "sum"
    })

    weekly = weekly.dropna(subset=["Open", "High", "Low", "Close"])
    weekly = weekly.reset_index()

    return weekly


def attach_weekly_to_stock(stock: StockDataset) -> StockDataset:
    stock.weekly_df = build_weekly_dataframe(stock.daily_df)
    return stock


def attach_weekly_to_market(market: MarketDataset) -> MarketDataset:
    market.weekly_df = build_weekly_dataframe(market.daily_df)
    return market
