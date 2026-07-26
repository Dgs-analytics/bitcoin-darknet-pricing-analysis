# ============================================================
# var_lag_selection.py
# PURPOSE: Find the right number of days to look back
# Think of this as setting the timer before you start cooking
# ============================================================

import pandas as pd
import numpy as np
from statsmodels.tsa.api import VAR
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data_loader import load_agora, load_btc, merge_datasets


def select_lag_order(merged_df, maxlags=10):
    """
    Uses VAR model to find the optimal number of lags.
    
    SIMPLE EXPLANATION:
    Imagine you want to know if yesterday's weather predicts
    today's weather. But how many days back should you look?
    1 day? 3 days? 7 days? This function finds the answer
    mathematically using three judges: AIC, BIC, and HQIC.
    
    AIC  = rewards accuracy, allows complexity
    BIC  = rewards simplicity, penalises complexity
    HQIC = balanced middle ground (we use this one)
    """

    # Prepare the two series we're testing
    # We use first differences (daily changes) since BTC was non-stationary
    merged_df['d_listing'] = merged_df['Avg_Listing_BTC'].diff()
    merged_df['d_btc'] = merged_df['Close (USD)'].diff()

    data = merged_df[['d_listing', 'd_btc']].dropna()

    print(f"Data points available for VAR: {len(data)}")
    print(f"Testing lag orders from 1 to {maxlags}...\n")

    # Build VAR model and test different lag lengths
    model = VAR(data)
    lag_results = model.select_order(maxlags=maxlags)

    print("=" * 60)
    print("VAR LAG SELECTION RESULTS")
    print("=" * 60)
    print(lag_results.summary())

    # Get the recommended lags from each criterion
    aic_lag = lag_results.aic
    bic_lag = lag_results.bic
    hqic_lag = lag_results.hqic

    print("\n" + "=" * 60)
    print("OPTIMAL LAG RECOMMENDATIONS")
    print("=" * 60)
    print(f"  AIC  suggests: {aic_lag} lag(s) — prioritises fit")
    print(f"  BIC  suggests: {bic_lag} lag(s) — prioritises simplicity")
    print(f"  HQIC suggests: {hqic_lag} lag(s) — balanced choice")
    print(f"\n  SELECTED LAG: {hqic_lag} (using HQIC as balanced criterion)")

    return hqic_lag, lag_results


def save_results(hqic_lag, lag_results):
    """Saves VAR lag selection results to outputs folder"""
    os.makedirs('outputs', exist_ok=True)
    with open('outputs/var_lag_results.txt', 'w') as f:
        f.write("VAR LAG SELECTION RESULTS\n")
        f.write("=" * 60 + "\n\n")
        f.write(str(lag_results.summary()))
        f.write(f"\n\nSELECTED LAG ORDER: {hqic_lag} (HQIC criterion)\n")
    print("Results saved to outputs/var_lag_results.txt")


if __name__ == "__main__":
    print("=" * 60)
    print("VAR LAG ORDER SELECTION")
    print("=" * 60)
    print()

    # Load data
    agora = load_agora()
    btc = load_btc()
    merged = merge_datasets(agora, btc)

    # Run lag selection
    optimal_lag, results = select_lag_order(merged)

    # Save results
    save_results(optimal_lag, results)

    print(f"\nThis lag value ({optimal_lag}) will be used in Granger Causality testing.")