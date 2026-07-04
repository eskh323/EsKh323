# validator.py

import pandas as pd
from typing import List

from config import (
    REQUIRED_STOCK_COLUMNS,
    REQUIRED_TASI_COLUMNS,
    MIN_DAILY_BARS
)
from models.domain import ValidationIssue, ValidationResult, StockDataset, MarketDataset


def _validate_required_columns(df: pd.DataFrame, required_columns: List[str]) -> List[ValidationIssue]:
    issues = []
    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        issues.append(ValidationIssue(
            level="error",
            message=f"أعمدة مفقودة: {missing}"
        ))

    return issues


def _validate_row_count(df: pd.DataFrame, symbol: str) -> List[ValidationIssue]:
    issues = []
    if len(df) < MIN_DAILY_BARS:
        issues.append(ValidationIssue(
            level="warning",
            message=f"عدد الصفوف قليل ({len(df)}) للسهم {symbol}"
        ))
    return issues


def _validate_dates(df: pd.DataFrame) -> List[ValidationIssue]:
    issues = []
    if "Date" not in df.columns:
        return issues

    if df["Date"].isna().any():
        issues.append(ValidationIssue(
            level="error",
            message="يوجد تواريخ فارغة"
        ))

    return issues


def _validate_ohlc_logic(df: pd.DataFrame) -> List[ValidationIssue]:
    issues = []

    required = ["Open", "High", "Low", "Close"]
    if any(col not in df.columns for col in required):
        return issues

    numeric_df = df.copy()

    for col in required:
        numeric_df[col] = pd.to_numeric(numeric_df[col], errors="coerce")

    invalid_rows = numeric_df[
        (numeric_df["High"] < numeric_df["Low"]) |
        (numeric_df["High"] < numeric_df["Open"]) |
        (numeric_df["High"] < numeric_df["Close"]) |
        (numeric_df["Low"] > numeric_df["Open"]) |
        (numeric_df["Low"] > numeric_df["Close"])
    ]

    if not invalid_rows.empty:
        issues.append(ValidationIssue(
            level="warning",
            message=f"يوجد {len(invalid_rows)} صف بقيم OHLC غير منطقية"
        ))

    return issues


def validate_stock_dataset(stock: StockDataset) -> ValidationResult:
    df = stock.daily_df
    issues = []

    issues.extend(_validate_required_columns(df, REQUIRED_STOCK_COLUMNS))
    issues.extend(_validate_row_count(df, stock.meta.symbol))
    issues.extend(_validate_dates(df))
    issues.extend(_validate_ohlc_logic(df))

    is_valid = not any(issue.level == "error" for issue in issues)

    return ValidationResult(
        symbol=stock.meta.symbol,
        is_valid=is_valid,
        issues=issues,
        row_count=len(df)
    )


def validate_market_dataset(market: MarketDataset) -> ValidationResult:
    df = market.daily_df
    issues = []

    issues.extend(_validate_required_columns(df, REQUIRED_TASI_COLUMNS))
    issues.extend(_validate_dates(df))
    issues.extend(_validate_ohlc_logic(df))

    is_valid = not any(issue.level == "error" for issue in issues)

    return ValidationResult(
        symbol=market.name,
        is_valid=is_valid,
        issues=issues,
        row_count=len(df)
    )
