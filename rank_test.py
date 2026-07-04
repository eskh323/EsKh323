# rank_test.py

from data_loader import load_all_data
from cleaner import clean_stock_dataset, clean_market_dataset
from weekly_aggregator import attach_weekly_to_stock, attach_weekly_to_market
from feature_builder import build_stock_features, build_market_features
from rank_engine import build_ranked_table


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

    prepared_stocks = {}

    for symbol, stock in result.stocks.items():
        stock = clean_stock_dataset(stock)
        stock = attach_weekly_to_stock(stock)

        stock = build_stock_features(
            stock,
            benchmark_daily_df=market.daily_df if market else None,
            benchmark_weekly_df=market.weekly_df if market else None
        )

        prepared_stocks[symbol] = stock

    ranked = build_ranked_table(prepared_stocks)

    print("\n🏆 أفضل 20 سهم:")
    print(
        ranked[
            [
                "Rank", "Symbol", "Name", "Close",
                "Final_Score", "Trend_Score", "Momentum_Score",
                "Relative_Score", "Structure_Score", "Risk_Score",
                "Setup_Label"
            ]
        ].head(20)
    )

    print("\n📉 أضعف 10 أسهم:")
    print(
        ranked[
            [
                "Rank", "Symbol", "Name", "Close",
                "Final_Score", "Trend_Score", "Momentum_Score",
                "Relative_Score", "Structure_Score", "Risk_Score",
                "Setup_Label"
            ]
        ].tail(10)
    )

    print("\n📌 توزيع التصنيفات:")
    print(ranked["Setup_Label"].value_counts(dropna=False))


if __name__ == "__main__":
    main()
