# ============================================================
# stationarity_test.py
# PURPOSE: Test whether our data is stable enough to analyse
# Think of this as checking your ingredients before cooking
# ============================================================

import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import adfuller
import sys
import os

# This line lets us use data_loader.py from the src folder
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data_loader import load_agora, load_btc, merge_datasets


def run_adf_test(series, name):
    """
    Runs the Augmented Dickey-Fuller test on a data series.
    Returns the result and prints a clean summary.
    
    SIMPLE EXPLANATION:
    Checks if the data is 'stable' (stationary) or 'wandering'
    (non-stationary). We need stable data before testing causality.
    p-value below 0.05 = stable = good to use.
    """
    result = adfuller(series.dropna(), autolag='AIC')

    adf_stat = result[0]
    p_value = result[1]
    lags_used = result[2]
    is_stationary = p_value < 0.05

    print(f"\nVariable: {name}")
    print(f"  ADF Statistic : {adf_stat:.4f}")
    print(f"  p-value       : {p_value:.4f}")
    print(f"  Lags Used     : {lags_used}")
    print(f"  Critical Values:")
    for key, val in result[4].items():
        print(f"    {key}: {val:.4f}")
    print(f"  RESULT: {'✓ STATIONARY (stable, good to use)' if is_stationary else '✗ NON-STATIONARY (needs fixing)'}")

    return is_stationary, p_value


def save_results(results_text):
    """Saves ADF results to outputs folder"""
    os.makedirs('outputs', exist_ok=True)
    with open('outputs/adf_results.txt', 'w') as f:
        f.write(results_text)
    print("\nResults saved to outputs/adf_results.txt")


if __name__ == "__main__":
    print("=" * 60)
    print("STATIONARITY TESTS — AUGMENTED DICKEY-FULLER")
    print("=" * 60)

    # Load data
    agora = load_agora()
    btc = load_btc()
    merged = merge_datasets(agora, btc)

    results_log = []
    results_log.append("AUGMENTED DICKEY-FULLER STATIONARITY TEST RESULTS\n")
    results_log.append("=" * 60 + "\n")

    print("\n--- TESTING LEVEL DATA (raw values) ---")
    results_log.append("\n--- LEVEL DATA ---\n")

    # Test 1: Darknet listing price (raw)
    s1, p1 = run_adf_test(
        merged['Avg_Listing_BTC'],
        'Avg Darknet Listing Price in BTC (Level)'
    )
    results_log.append(f"Darknet Listing Price (Level): p={p1:.4f}, Stationary={s1}\n")

    # Test 2: BTC close price (raw)
    s2, p2 = run_adf_test(
        merged['Close (USD)'],
        'BTC Market Close Price in USD (Level)'
    )
    results_log.append(f"BTC Close Price (Level): p={p2:.4f}, Stationary={s2}\n")

    # First differences
    merged['d_listing'] = merged['Avg_Listing_BTC'].diff()
    merged['d_btc'] = merged['Close (USD)'].diff()

    print("\n--- TESTING FIRST DIFFERENCES (daily changes) ---")
    print("(If level data was non-stationary, we use daily changes instead)")
    results_log.append("\n--- FIRST DIFFERENCES ---\n")

    # Test 3: Darknet listing price (first difference)
    s3, p3 = run_adf_test(
        merged['d_listing'].dropna(),
        'Darknet Listing Price — First Difference (daily change)'
    )
    results_log.append(f"Darknet Listing Price (1st Diff): p={p3:.4f}, Stationary={s3}\n")

    # Test 4: BTC close price (first difference)
    s4, p4 = run_adf_test(
        merged['d_btc'].dropna(),
        'BTC Close Price — First Difference (daily change)'
    )
    results_log.append(f"BTC Close Price (1st Diff): p={p4:.4f}, Stationary={s4}\n")

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Darknet price (raw)      : {'✓ Stationary' if s1 else '✗ Non-stationary'}")
    print(f"BTC price (raw)          : {'✓ Stationary' if s2 else '✗ Non-stationary'}")
    print(f"Darknet price (1st diff) : {'✓ Stationary' if s3 else '✗ Non-stationary'}")
    print(f"BTC price (1st diff)     : {'✓ Stationary' if s4 else '✗ Stationary'}")

    if s3 and s4:
        print("\n✓ Both first-differenced series are stationary.")
        print("  We will use DAILY CHANGES for Granger Causality testing.")
    
    results_log.append("\nCONCLUSION: Use first-differenced series for Granger testing.\n")
    save_results("".join(results_log))