"""
features.py  -  Feature engineering for tender anomaly detection
"""
import pandas as pd
import numpy as np

FEATURE_COLS = [
    "num_bidders",
    "bid_window_days",
    "price_deviation_pct",
    "single_bidder",
    "company_age_years",
    "past_win_rate",
    "value_per_day",          # engineered
    "bidder_price_ratio",     # engineered
]

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Avoid divide by zero
    df["bid_window_days"] = df["bid_window_days"].replace(0, 0.5)
    df["num_bidders"]     = df["num_bidders"].replace(0, 1)

    # New features
    df["value_per_day"]      = df["awarded_value_lakhs"] / df["bid_window_days"]
    df["bidder_price_ratio"] = df["price_deviation_pct"] / df["num_bidders"]

    # Clip outliers
    df["price_deviation_pct"] = df["price_deviation_pct"].clip(-200, 300)
    df["value_per_day"]       = df["value_per_day"].clip(0, df["value_per_day"].quantile(0.99))

    return df

def get_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    df = engineer_features(df)
    return df[FEATURE_COLS].fillna(0)
