# foundation_test.py

from data_loader import load_all_data
from validator import validate_stock_dataset, validate_market_dataset
from cleaner import clean_stock_dataset, clean_market_dataset
from weekly_aggregator import attach_weekly_to_stock, attach_weekly_to_market


def main():
    result = load_all_data()

    print("=" * 60)
    print(f"عدد الأسهم المحملة: {len(result.stocks)}")
    print(f"أخطاء التحميل: {result.errors}")
    print("=" * 60)

    if result.market:
        market_validation = validate_market_dataset(result.market)
        print(f"تاسي صالح؟ {market_validation.is_valid}")
        for issue in market_validation.issues:
            print(f"[{issue.level}] {issue.message}")

        result.market = clean_market_dataset(result.market)
        result.market = attach_weekly_to_market(result.market)

        print(f"صفوف تاسي اليومية بعد التنظيف: {len(result.market.daily_df)}")
        print(f"صفوف تاسي الأسبوعية: {len(result.market.weekly_df)}")

    print("=" * 60)

    sample_symbols = list(result.stocks.keys())[:5]
    for symbol in sample_symbols:
        stock = result.stocks[symbol]

        validation = validate_stock_dataset(stock)
        print(f"\nالسهم: {symbol} | صالح؟ {validation.is_valid}")
        for issue in validation.issues:
            print(f"  [{issue.level}] {issue.message}")

        stock = clean_stock_dataset(stock)
        stock = attach_weekly_to_stock(stock)

        print(f"  يومي بعد التنظيف: {len(stock.daily_df)}")
        print(f"  أسبوعي: {len(stock.weekly_df)}")
        print(f"  آخر 2 صف يومي:")
        print(stock.daily_df.tail(2))
        print(f"  آخر 2 صف أسبوعي:")
        print(stock.weekly_df.tail(2))


if __name__ == "__main__":
    main()
