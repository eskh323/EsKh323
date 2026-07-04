# data_loader.py

import json
import pandas as pd
from typing import Dict, Optional

from path_utils import STOCKS_FILE, TASI_FILE
from config import DEFAULT_SECTOR
from models.domain import StockMeta, StockDataset, MarketDataset, LoadResult


def _to_dataframe(records):
    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    # توحيد الأعمدة المتوقعة
    expected_cols = ["Date", "Open", "High", "Low", "Close", "Volume"]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = pd.NA

    return df


def load_stocks_data(file_path: str = STOCKS_FILE) -> Dict[str, StockDataset]:
    with open(file_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    stocks = {}

    for symbol, payload in raw_data.items():
        name = payload.get("name", symbol)
        last_updated = payload.get("last_updated")
        records = payload.get("data", [])

        df = _to_dataframe(records)

        meta = StockMeta(
            symbol=symbol,
            name=name,
            sector=DEFAULT_SECTOR,
            last_updated=last_updated,
            source_file=file_path
        )

        stocks[symbol] = StockDataset(
            meta=meta,
            daily_df=df
        )

    return stocks


def load_tasi_data(file_path: str = TASI_FILE) -> Optional[MarketDataset]:
    with open(file_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    records = raw_data.get("data", [])
    df = _to_dataframe(records)

    return MarketDataset(
        name="TASI",
        daily_df=df,
        source_file=file_path
    )


def load_all_data(
    stocks_file: str = STOCKS_FILE,
    tasi_file: str = TASI_FILE
) -> LoadResult:
    errors = []
    warnings = []

    stocks = {}
    market = None

    try:
        stocks = load_stocks_data(stocks_file)
    except Exception as e:
        errors.append(f"فشل تحميل بيانات الأسهم: {e}")

    try:
        market = load_tasi_data(tasi_file)
    except Exception as e:
        errors.append(f"فشل تحميل بيانات تاسي: {e}")

    return LoadResult(
        stocks=stocks,
        market=market,
        errors=errors,
        warnings=warnings
    )
