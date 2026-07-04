# report_test.py

from data_loader import load_all_data
from cleaner import clean_stock_dataset, clean_market_dataset
from weekly_aggregator import attach_weekly_to_stock, attach_weekly_to_market
from feature_builder import build_stock_features, build_market_features
from rank_engine import build_ranked_table
from report_exporter import (
    export_ranked_csv,
    export_ranked_json,
    build_market_summary,
    export_market_summary_json,
    export_top_list,
    export_bottom_list,
    export_watchlists,
)


def main():
    result = load_all_data()

    print("=" * 60)
    print(f"عدد الأسهم: {len(result.stocks)}")
    print(f"أخطاء التحميل: {result.errors}")
    print("=" * 60)

    market = None
    if result.market:
        print("⏳ تجهيز السوق...")
        market = clean_market_dataset(result.market)
        market = attach_weekly_to_market(market)
        market = build_market_features(market)
        print("✅ تم تجهيز السوق")

    prepared_stocks = {}
    total = len(result.stocks)

    for i, (symbol, stock) in enumerate(result.stocks.items(), 1):
        print(f"[{i}/{total}] تجهيز {symbol} - {stock.meta.name}")

        stock = clean_stock_dataset(stock)
        stock = attach_weekly_to_stock(stock)
        stock = build_stock_features(
            stock,
            benchmark_daily_df=market.daily_df if market else None,
            benchmark_weekly_df=market.weekly_df if market else None
        )
        prepared_stocks[symbol] = stock

    print("\n⏳ بناء جدول الترتيب...")
    ranked = build_ranked_table(prepared_stocks)
    print("✅ تم بناء جدول الترتيب")

    print("\n⏳ تصدير الملفات...")
    csv_path = export_ranked_csv(ranked)
    json_path = export_ranked_json(ranked)

    summary = build_market_summary(ranked)
    summary_path = export_market_summary_json(summary)

    top_path = export_top_list(ranked, top_n=20)
    bottom_path = export_bottom_list(ranked, bottom_n=10)
    watchlist_paths = export_watchlists(ranked)

    print("✅ تم التصدير بنجاح")
    print("\nالملفات الناتجة:")
    print(f"- CSV كامل: {csv_path}")
    print(f"- JSON كامل: {json_path}")
    print(f"- Market Summary: {summary_path}")
    print(f"- Top 20: {top_path}")
    print(f"- Bottom 10: {bottom_path}")
    print(f"- Leaders Watchlist: {watchlist_paths['leaders']}")
    print(f"- Uptrends Watchlist: {watchlist_paths['uptrends']}")
    print(f"- Breakouts Watchlist: {watchlist_paths['breakouts']}")
    print(f"- Weak Watchlist: {watchlist_paths['weak']}")

    print("\nملخص السوق:")
    for k, v in summary.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
