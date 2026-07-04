# relative_test.py

from data_loader import load_all_data
from cleaner import clean_stock_dataset, clean_market_dataset
from weekly_aggregator import attach_weekly_to_stock, attach_weekly_to_market
from feature_builder import build_stock_features, build_market_features


def print_last_columns(df, title, cols):
    print(f"\n--- {title} ---")
    existing_cols = [c for c in cols if c in df.columns]
    print(df[existing_cols].tail(3))


def main():
    result = load_all_data()

    print("=" * 60)
    print(f"عدد الأسهم: {len(result.stocks)}")
    print(f"أخطاء التحميل: {result.errors}")
    print("=" * 60)

    market = None
    if result.market:
        market = clean_market_dataset(result.market)
        market = attach_weekly_to_market(market)
        market = build_market_features(market)

        print_last_columns(
            market.daily_df,
            "TASI Daily Base",
            ["Date", "Close", "RSI_14", "ATR_14", "CMF_20", "MFI_14"]
        )

    print("\n" + "=" * 60)

    sample_symbols = list(result.stocks.keys())[:5]
    for symbol in sample_symbols:
        stock = result.stocks[symbol]
        stock = clean_stock_dataset(stock)
        stock = attach_weekly_to_stock(stock)

        stock = build_stock_features(
            stock,
            benchmark_daily_df=market.daily_df if market else None,
            benchmark_weekly_df=market.weekly_df if market else None
        )

        print(f"\n🏢 السهم: {symbol} - {stock.meta.name}")

        print_last_columns(
            stock.daily_df,
            "Daily Relative Features",
            [
                "Date", "Close",
                "CMF_20", "MFI_14",
                "Benchmark_Close",
                "RS_Ratio", "RS_Ratio_SMA_20",
                "Relative_Return_20D_Pct",
                "Relative_Return_50D_Pct",
                "Corr_20", "Beta_20"
            ]
        )

        print_last_columns(
            stock.weekly_df,
            "Weekly Relative Features",
            [
                "Date", "Close",
                "CMF_20", "MFI_14",
                "Benchmark_Close",
                "RS_Ratio",
                "Relative_Return_20D_Pct",
                "Corr_20", "Beta_20"
            ]
        )


if __name__ == "__main__":
    main()
