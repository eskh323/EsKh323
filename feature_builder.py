# feature_builder.py

from models.domain import StockDataset, MarketDataset
from indicators_trend import add_multi_trend_indicators
from indicators_momentum import add_multi_momentum_indicators
from indicators_volatility import add_multi_volatility_indicators
from indicators_volume import add_multi_volume_indicators
from indicators_moneyflow import add_multi_moneyflow_indicators
from indicators_relative import add_multi_relative_indicators
from indicators_gaps import add_gap_indicators
from indicators_structure import add_multi_structure_indicators


def build_feature_dataframe(df):
    out = df.copy()

    out = add_multi_trend_indicators(out)
    out = add_multi_momentum_indicators(out)
    out = add_multi_volatility_indicators(out)
    out = add_multi_volume_indicators(out)
    out = add_multi_moneyflow_indicators(out)
    out = add_gap_indicators(out)
    out = add_multi_structure_indicators(out)

    return out


def build_stock_features(stock: StockDataset, benchmark_daily_df=None, benchmark_weekly_df=None) -> StockDataset:
    stock.daily_df = build_feature_dataframe(stock.daily_df)

    if benchmark_daily_df is not None and not benchmark_daily_df.empty:
        stock.daily_df = add_multi_relative_indicators(stock.daily_df, benchmark_daily_df)

    if stock.weekly_df is not None and not stock.weekly_df.empty:
        stock.weekly_df = build_feature_dataframe(stock.weekly_df)

        if benchmark_weekly_df is not None and not benchmark_weekly_df.empty:
            stock.weekly_df = add_multi_relative_indicators(stock.weekly_df, benchmark_weekly_df)

    return stock


def build_market_features(market: MarketDataset) -> MarketDataset:
    market.daily_df = build_feature_dataframe(market.daily_df)

    if market.weekly_df is not None and not market.weekly_df.empty:
        market.weekly_df = build_feature_dataframe(market.weekly_df)

    return market
