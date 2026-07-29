# ============================================================
# data_loader.py
# PURPOSE: Load and clean both Excel files
# This is the foundation — every other file depends on this
# ============================================================
"""
data_loader.py

Handles loading, cleaning and merging of:
- Agora darknet marketplace listings (109,098 records)
- Bitcoin OHLCV price data (553 daily observations)

Key cleaning steps:
- Extracts numeric price from '0.05 BTC' string format
- Extracts numeric rating from '4.96/5' string format  
- Parses mixed date formats
- Removes zero-price and null records
- Merges datasets on daily date overlap

Returns clean dataframes ready for statistical analysis.
"""

import pandas as pd
import numpy as np

def load_agora():
    """
    Loads the Agora darknet marketplace data.
    Cleans the Price and Rating columns.
    Returns a clean dataframe ready for analysis.
    """
    df = pd.read_excel(
        'data/Agora_Cleaned_Final.xlsx',
        sheet_name='Clean Market Data'
    )

    # Fix dates
    df['Scrape_Date'] = pd.to_datetime(
        df['Scrape_Date'], format='mixed', errors='coerce'
    )

    # Fix price — remove ' BTC' text and convert to number
    df['Price_Clean'] = pd.to_numeric(
        df['Price'].astype(str).str.extract(r'([\d.]+)')[0],
        errors='coerce'
    )

    # Fix rating — extract number from '4.96/5' format
    df['Rating_Clean'] = pd.to_numeric(
        df['Rating'].astype(str).str.extract(r'([\d.]+)')[0],
        errors='coerce'
    )

    # Remove rows with no price or date
    df = df.dropna(subset=['Scrape_Date', 'Price_Clean'])
    df = df[df['Price_Clean'] > 0]

    print(f"Agora data loaded: {len(df):,} listings")
    print(f"Date range: {df['Scrape_Date'].min().date()} to {df['Scrape_Date'].max().date()}")

    return df


def load_btc():
    """
    Loads the Bitcoin price data.
    Returns a clean dataframe with Date and Close price.
    """
    df = pd.read_excel('data/BTC_Price_Formatted.xlsx')

    df['Date'] = pd.to_datetime(
        df['Date'], format='mixed', errors='coerce'
    )

    df = df.dropna(subset=['Date', 'Close (USD)'])
    df = df.sort_values('Date').reset_index(drop=True)

    print(f"BTC data loaded: {len(df):,} daily observations")
    print(f"Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")

    return df


def merge_datasets(agora_df, btc_df):
    """
    Merges daily average darknet listing price with BTC close price.
    Returns a time series dataframe ready for statistical analysis.
    """
    # Calculate daily average listing price
    daily = agora_df.groupby('Scrape_Date')['Price_Clean'].mean().reset_index()
    daily.columns = ['Date', 'Avg_Listing_BTC']

    # Merge with BTC price
    merged = pd.merge(
        daily,
        btc_df[['Date', 'Close (USD)']],
        on='Date',
        how='inner'
    )

    merged = merged.dropna()
    merged = merged.sort_values('Date').reset_index(drop=True)

    print(f"\nMerged dataset: {len(merged):,} overlapping days")
    print(f"Date range: {merged['Date'].min().date()} to {merged['Date'].max().date()}")

    return merged


# Quick test — runs only when you run this file directly
if __name__ == "__main__":
    print("=== LOADING DATA ===\n")
    agora = load_agora()
    print()
    btc = load_btc()
    print()
    merged = merge_datasets(agora, btc)
    print("\nSample of merged data:")
    print(merged.head())