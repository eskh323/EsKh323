# cleaner.py

import pandas as pd
from models.domain import StockDataset, MarketDataset


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()

    cleaned = df.copy()

    # تحويل التاريخ
    cleaned["Date"] = pd.to_datetime(cleaned["Date"], errors="coerce")

    # تحويل الأعمدة الرقمية
    numeric_cols = ["Open", "High", "Low", "Close", "Volume"]
    for col in numeric_cols:
        if col in cleaned.columns:
            cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    # حذف الصفوف التي لا تحتوي على قيم أساسية
    required_core = ["Date", "Open", "High", "Low", "Close", "Volume"]
    existing_required = [col for col in required_core if col in cleaned.columns]
    cleaned = cleaned.dropna(subset=existing_required)

    # حذف التكرار بالتاريخ
    cleaned = cleaned.drop_duplicates(subset=["Date"], keep="last")

    # ترتيب زمني
    cleaned = cleaned.sort_values("Date").reset_index(drop=True)

    # حذف القيم غير المنطقية
    cleaned = cleaned[
        (cleaned["High"] >= cleaned["Low"]) &
        (cleaned["High"] >= cleaned["Open"]) &
        (cleaned["High"] >= cleaned["Close"]) &
        (cleaned["Low"] <= cleaned["Open"]) &
        (cleaned["Low"] <= cleaned["Close"]) &
        (cleaned["Volume"] >= 0)
    ]

    # إعادة التاريخ إلى نص موحد أو يمكن إبقاؤه datetime
    # سنبقيه datetime حاليًا لأن هذا أفضل للتحليل
    return cleaned.reset_index(drop=True)


def clean_stock_dataset(stock: StockDataset) -> StockDataset:
    stock.daily_df = _clean_dataframe(stock.daily_df)
    return stock


def clean_market_dataset(market: MarketDataset) -> MarketDataset:
    market.daily_df = _clean_dataframe(market.daily_df)
    return market
