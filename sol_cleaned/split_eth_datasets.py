import pandas as pd


# =====================================================
# Split a dataset into train/val/test
# =====================================================
def split_dataset(csv_path, prefix, train_ratio=0.7, val_ratio=0.15):
    """Split a CSV file into train, validation, and test sets."""
    
    print(f"\nSplitting {csv_path} ...")

    # Load data
    df = pd.read_csv(csv_path)

    # Ensure sorted timeline if available
    if "open_time" in df.columns:
        df["open_time"] = pd.to_datetime(df["open_time"])
        df = df.sort_values("open_time")

    # Determine split positions
    total_rows = len(df)
    train_end = int(total_rows * train_ratio)
    val_end = int(total_rows * (train_ratio + val_ratio))

    # Perform slicing
    train_df = df.iloc[:train_end]
    val_df = df.iloc[train_end:val_end]
    test_df = df.iloc[val_end:]

    # File output names
    train_path = f"{prefix}_train.csv"
    val_path = f"{prefix}_val.csv"
    test_path = f"{prefix}_test.csv"

    # Save files
    train_df.to_csv(train_path, index=False)
    val_df.to_csv(val_path, index=False)
    test_df.to_csv(test_path, index=False)

    # Info logs
    print(f"✔ Saved {train_path}  → {len(train_df)} rows")
    print(f"✔ Saved {val_path}    → {len(val_df)} rows")
    print(f"✔ Saved {test_path}   → {len(test_df)} rows")


# =====================================================
# Run splitting for all SOL datasets
# =====================================================
split_dataset("sol_hourly_with_marketcap.csv", "sol_hourly")
split_dataset("sol_daily_with_marketcap.csv", "sol_daily")
split_dataset("sol_weekly_with_marketcap.csv", "sol_weekly")

