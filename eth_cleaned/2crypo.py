from binance.client import Client
import pandas as pd
import datetime as dt
import requests

# Initialize Binance client
client = Client()


# -----------------------------------------------------
# Fetch circulating supply from CoinGecko
# -----------------------------------------------------
def get_circulating_supply(coin_id="ethereum"):
    """
    Returns the circulating supply for a given cryptocurrency
    using the CoinGecko API.
    """
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}"
    data = requests.get(url).json()
    return data["market_data"]["circulating_supply"]


# -----------------------------------------------------
# Download OHLCV data from Binance
# -----------------------------------------------------
def get_binance_data(symbol, interval, years):
    """
    Downloads historical OHLCV data from Binance for a specified
    symbol, interval, and time range in years.
    """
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

    # Convert timestamps to datetime
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms")
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms")

    # Ensure numeric fields are numbers
    numeric_cols = ["open", "high", "low", "close", "volume"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Sort in ascending order
    df.sort_values("open_time", inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


# -----------------------------------------------------
# Clean and prepare dataframe
# -----------------------------------------------------
def clean_dataframe(df):
    """
    Removes duplicate timestamps and fills missing values.
    """
    df = df.drop_duplicates(subset=["open_time"])
    df = df.fillna(method="ffill")
    df = df.fillna(method="bfill")
    return df


# -----------------------------------------------------
# Add market cap column
# -----------------------------------------------------
def add_market_cap(df, coin_id="ethereum"):
    """
    Calculates market cap based on close price and circulating supply.
    """
    supply = get_circulating_supply(coin_id)
    df["market_cap"] = df["close"] * supply
    return df


# -----------------------------------------------------
# ETH - Daily Data
# -----------------------------------------------------
eth_daily = get_binance_data("ETHUSDT", Client.KLINE_INTERVAL_1DAY, 5)
eth_daily = clean_dataframe(eth_daily)
eth_daily = add_market_cap(eth_daily, "ethereum")
eth_daily.to_csv("eth_daily_with_marketcap.csv", index=False)


# -----------------------------------------------------
# ETH - Weekly Data
# -----------------------------------------------------
eth_weekly = get_binance_data("ETHUSDT", Client.KLINE_INTERVAL_1WEEK, 5)
eth_weekly = clean_dataframe(eth_weekly)
eth_weekly = add_market_cap(eth_weekly, "ethereum")
eth_weekly.to_csv("eth_weekly_with_marketcap.csv", index=False)


# -----------------------------------------------------
# ETH - Hourly Data
# -----------------------------------------------------
eth_hourly = get_binance_data("ETHUSDT", Client.KLINE_INTERVAL_1HOUR, 5)
eth_hourly = clean_dataframe(eth_hourly)
eth_hourly = add_market_cap(eth_hourly, "ethereum")
eth_hourly.to_csv("eth_hourly_with_marketcap.csv", index=False)


# -----------------------------------------------------
# Completion message
# -----------------------------------------------------
print("Saved all ETH files:")
print(" - eth_daily_with_marketcap.csv")
print(" - eth_weekly_with_marketcap.csv")
print(" - eth_hourly_with_marketcap.csv")

