import pandas as pd


# =====================================================
# Split a CSV dataset into train/val/test
# =====================================================
def split_dataset(csv_path, prefix, train_ratio=0.7, val_ratio=0.15):
    """Split a CSV file into training, validation, and testing subsets."""

    print(f"\nSplitting {csv_path} ...")

    # Load input file
    df = pd.read_csv(csv_path)

    # Keep data sorted by time if available
    if "open_time" in df.columns:
        df["open_time"] = pd.to_datetime(df["open_time"])
        df = df.sort_values("open_time")

    # Determine index boundaries
    total = len(df)
    train_end = int(total * train_ratio)
    val_end = int(total * (train_ratio + val_ratio))

    # Create data slices
    train_df = df.iloc[:train_end]
    val_df = df.iloc[train_end:val_end]
    test_df = df.iloc[val_end:]

    # Output file names
    train_file = f"{prefix}_train.csv"
    val_file = f"{prefix}_val.csv"
    test_file = f"{prefix}_test.csv"

    # Save splits
    train_df.to_csv(train_file, index=False)
    val_df.to_csv(val_file, index=False)
    test_df.to_csv(test_file, index=False)

    # Log results
    print(f"✔ Saved {train_file}  → {len(train_df)} rows")
    print(f"✔ Saved {val_file}    → {len(val_df)} rows")
    print(f"✔ Saved {test_file}   → {len(test_df)} rows")


# =====================================================
# Run splits for DOGE datasets
# =====================================================
split_dataset("doge_hourly_with_marketcap.csv", "doge_hourly")
split_dataset("doge_daily_with_marketcap.csv", "doge_daily")
split_dataset("doge_weekly_with_marketcap.csv", "doge_weekly")
