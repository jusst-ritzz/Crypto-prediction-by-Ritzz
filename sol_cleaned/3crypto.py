from binance.client import Client
import pandas as pd
import datetime as dt
import requests

# Binance client (no API key required for public data)
client = Client()


# =====================================================
# 1. Get circulating supply from CoinGecko
# =====================================================
def get_circulating_supply(coin_id="solana"):
    """Fetch circulating supply for a coin from CoinGecko."""
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}"
    response = requests.get(url).json()
    return response["market_data"]["circulating_supply"]


# =====================================================
# 2. Download OHLCV data from Binance
# =====================================================
def get_binance_data(symbol, interval, years):
    """Download and format historical OHLCV data from Binance."""
    
    # Convert years → milliseconds
    ms_per_day = 24 * 60 * 60 * 1000
    end_time = int(dt.datetime.now().timestamp() * 1000)
    start_time = end_time - years * 365 * ms_per_day

    # Fetch kline rows
    raw_klines = client.get_historical_klines(symbol, interval, start_time, end_time)

    # Binance OHLCV columns
    columns = [
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "number_of_trades",
        "taker_buy_base", "taker_buy_quote", "ignore"
    ]

    df = pd.DataFrame(raw_klines, columns=columns)

    # Fix timestamps
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms")
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms")

    # Convert numeric fields
    numeric_cols = ["open", "high", "low", "close", "volume"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Sort by time
    df = df.sort_values("open_time").reset_index(drop=True)
    return df


# =====================================================
# 3. Clean DataFrame
# =====================================================
def clean_dataframe(df):
    """Remove duplicates and fill missing values."""
    df = df.drop_duplicates(subset=["open_time"])
    df = df.fillna(method="ffill")
    df = df.fillna(method="bfill")
    return df


# =====================================================
# 4. Add Market Cap Column
# =====================================================
def add_market_cap(df, coin_id="solana"):
    """Add market capitalization column."""
    supply = get_circulating_supply(coin_id)
    df["market_cap"] = df["close"] * supply
    return df


# =====================================================
# 5. Generate and save datasets for SOL
# =====================================================

# DAILY
sol_daily = get_binance_data("SOLUSDT", Client.KLINE_INTERVAL_1DAY, 5)
sol_daily = clean_dataframe(sol_daily)
sol_daily = add_market_cap(sol_daily, "solana")
sol_daily.to_csv("sol_daily_with_marketcap.csv", index=False)

# WEEKLY
sol_weekly = get_binance_data("SOLUSDT", Client.KLINE_INTERVAL_1WEEK, 5)
sol_weekly = clean_dataframe(sol_weekly)
sol_weekly = add_market_cap(sol_weekly, "solana")
sol_weekly.to_csv("sol_weekly_with_marketcap.csv", index=False)

# HOURLY
sol_hourly = get_binance_data("SOLUSDT", Client.KLINE_INTERVAL_1HOUR, 5)
sol_hourly = clean_dataframe(sol_hourly)
sol_hourly = add_market_cap(sol_hourly, "solana")
sol_hourly.to_csv("sol_hourly_with_marketcap.csv", index=False)


# =====================================================
# Final Output
# =====================================================
print("Saved all SOL files:")
print(" - sol_daily_with_marketcap.csv")
print(" - sol_weekly_with_marketcap.csv")
print(" - sol_hourly_with_marketcap.csv")
