from binance.client import Client
import pandas as pd
import datetime as dt
import requests

client = Client()


# =====================================================
# Fetch circulating supply from CoinGecko
# =====================================================
def get_circulating_supply(coin_id="dogecoin"):
    """Retrieve circulating supply from CoinGecko."""
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}"
    data = requests.get(url).json()
    return data["market_data"]["circulating_supply"]


# =====================================================
# Download OHLCV data from Binance
# =====================================================
def get_binance_data(symbol, interval, years):
    """Download Binance historical OHLCV data for given symbol/interval."""
    
    ms_per_day = 24 * 60 * 60 * 1000
    end_time = int(dt.datetime.now().timestamp() * 1000)
    start_time = end_time - years * 365 * ms_per_day

    # Fetch raw kline data
    klines = client.get_historical_klines(symbol, interval, start_time, end_time)

    # Binance output column mapping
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
    numeric_cols = ["open", "high", "low", "close", "volume"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Sort chronologically
    df.sort_values("open_time", inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


# =====================================================
# Clean dataframe: remove duplicates, handle missing values
# =====================================================
def clean_dataframe(df):
    """Remove duplicate timestamps and fill missing values."""
    df = df.drop_duplicates(subset=["open_time"])
    df = df.fillna(method="ffill").fillna(method="bfill")
    return df


# =====================================================
# Add market capitalization column
# =====================================================
def add_market_cap(df, coin_id="dogecoin"):
    """Add market_cap = close_price × circulating_supply."""
    supply = get_circulating_supply(coin_id)
    df["market_cap"] = df["close"] * supply
    return df


# =====================================================
# DOGE DAILY DATA
# =====================================================
doge_daily = get_binance_data("DOGEUSDT", Client.KLINE_INTERVAL_1DAY, 5)
doge_daily = clean_dataframe(doge_daily)
doge_daily = add_market_cap(doge_daily, "dogecoin")
doge_daily.to_csv("doge_daily_with_marketcap.csv", index=False)

# =====================================================
# DOGE WEEKLY DATA
# =====================================================
doge_weekly = get_binance_data("DOGEUSDT", Client.KLINE_INTERVAL_1WEEK, 5)
doge_weekly = clean_dataframe(doge_weekly)
doge_weekly = add_market_cap(doge_weekly, "dogecoin")
doge_weekly.to_csv("doge_weekly_with_marketcap.csv", index=False)

# =====================================================
# DOGE HOURLY DATA
# =====================================================
doge_hourly = get_binance_data("DOGEUSDT", Client.KLINE_INTERVAL_1HOUR, 5)
doge_hourly = clean_dataframe(doge_hourly)
doge_hourly = add_market_cap(doge_hourly, "dogecoin")
doge_hourly.to_csv("doge_hourly_with_marketcap.csv", index=False)

# Confirmation message
print("Saved all DOGE files:")
print(" - doge_daily_with_marketcap.csv")
print(" - doge_weekly_with_marketcap.csv")
print(" - doge_hourly_with_marketcap.csv")
