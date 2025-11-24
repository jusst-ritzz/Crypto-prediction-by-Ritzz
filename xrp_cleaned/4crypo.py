from binance.client import Client
import pandas as pd
import datetime as dt
import requests

client = Client()


# =====================================================
# Fetch circulating supply from CoinGecko
# =====================================================
def get_circulating_supply(coin_id="ripple"):
    """Return the circulating supply for a given coin."""
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}"
    data = requests.get(url).json()
    return data["market_data"]["circulating_supply"]


# =====================================================
# Download OHLCV data from Binance
# =====================================================
def get_binance_data(symbol, interval, years):
    """Download historical Binance OHLCV data."""
    
    ms_per_day = 24 * 60 * 60 * 1000
    end_time = int(dt.datetime.now().timestamp() * 1000)
    start_time = end_time - years * 365 * ms_per_day

    klines = client.get_historical_klines(symbol, interval, start_time, end_time)

    columns = [
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "number_of_trades",
        "taker_buy_base", "taker_buy_quote", "ignore"
    ]

    df = pd.DataFrame(klines, columns=columns)

    # Convert timestamps
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms")
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms")

    # Convert numeric fields
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="ignore")

    df.sort_values("open_time", inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


# =====================================================
# Clean DataFrame
# =====================================================
def clean_dataframe(df):
    """Remove duplicates and fill missing values."""
    df = df.drop_duplicates(subset=["open_time"])
    df = df.fillna(method="ffill")
    df = df.fillna(method="bfill")
    return df


# =====================================================
# Add Market Cap Column
# =====================================================
def add_market_cap(df, coin_id="ripple"):
    """Add market cap = close price × circulating supply."""
    supply = get_circulating_supply(coin_id)
    df["market_cap"] = df["close"] * supply
    return df


# =====================================================
# XRP — Daily
# =====================================================
xrp_daily = get_binance_data("XRPUSDT", Client.KLINE_INTERVAL_1DAY, 5)
xrp_daily = clean_dataframe(xrp_daily)
xrp_daily = add_market_cap(xrp_daily, "ripple")
xrp_daily.to_csv("xrp_daily_with_marketcap.csv", index=False)

# =====================================================
# XRP — Weekly
# =====================================================
xrp_weekly = get_binance_data("XRPUSDT", Client.KLINE_INTERVAL_1WEEK, 5)
xrp_weekly = clean_dataframe(xrp_weekly)
xrp_weekly = add_market_cap(xrp_weekly, "ripple")
xrp_weekly.to_csv("xrp_weekly_with_marketcap.csv", index=False)

# =====================================================
# XRP — Hourly
# =====================================================
xrp_hourly = get_binance_data("XRPUSDT", Client.KLINE_INTERVAL_1HOUR, 5)
xrp_hourly = clean_dataframe(xrp_hourly)
xrp_hourly = add_market_cap(xrp_hourly, "ripple")
xrp_hourly.to_csv("xrp_hourly_with_marketcap.csv", index=False)

print("Saved all XRP files:")
print(" - xrp_daily_with_marketcap.csv")
print(" - xrp_weekly_with_marketcap.csv")
print(" - xrp_hourly_with_marketcap.csv")
