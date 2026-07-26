# ============================================================
# granger_causality.py
# PURPOSE: The core test — does BTC price predict darknet prices?
# This is the main finding of your entire research
# ============================================================

import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import grangercausalitytests
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data_loader import load_agora, load_btc, merge_datasets


def run_granger_test(merged_df, max_lag=4):
    """
    Runs Granger Causality test in both directions.
    
    SIMPLE EXPLANATION:
    Tests two questions simultaneously:
    Q1: Does BTC price history predict darknet listing prices?
    Q2: Does darknet listing price history predict BTC prices?
    
    If Q1 = YES and Q2 = NO — clean one-way causality confirmed.
    p-value below 0.05 = significant = YES.
    """

    # Prepare first-differenced data
    merged_df['d_listing'] = merged_df['Avg_Listing_BTC'].diff()
    merged_df['d_btc'] = merged_df['Close (USD)'].diff()
    data = merged_df[['d_listing', 'd_btc']].dropna()

    results_log = []
    results_log.append("GRANGER CAUSALITY TEST RESULTS\n")
    results_log.append("=" * 60 + "\n\n")

    # --------------------------------------------------------
    # TEST A: Does BTC predict darknet prices?
    # --------------------------------------------------------
    print("\n" + "=" * 60)
    print("TEST A: Does BTC price Granger-cause Darknet prices?")
    print("(Does knowing BTC history help predict darknet prices?)")
    print("=" * 60)

    results_log.append("TEST A: BTC → Darknet Listing Price\n")
    results_log.append("-" * 40 + "\n")

    gc_btc_to_dark = grangercausalitytests(
        data[['d_listing', 'd_btc']],
        maxlag=max_lag,
        verbose=False
    )

    any_significant_a = False
    for lag in range(1, max_lag + 1):
        f_stat = gc_btc_to_dark[lag][0]['ssr_ftest'][0]
        p_val = gc_btc_to_dark[lag][0]['ssr_ftest'][1]
        significant = p_val < 0.05
        if significant:
            any_significant_a = True
        symbol = "✓ SIGNIFICANT" if significant else "✗ not significant"
        print(f"  Lag {lag}: F-stat = {f_stat:.4f}, p-value = {p_val:.4f}  {symbol}")
        results_log.append(f"Lag {lag}: F={f_stat:.4f}, p={p_val:.4f}, Significant={significant}\n")

    # --------------------------------------------------------
    # TEST B: Does darknet predict BTC prices?
    # --------------------------------------------------------
    print("\n" + "=" * 60)
    print("TEST B: Does Darknet price Granger-cause BTC prices?")
    print("(Does knowing darknet history help predict BTC prices?)")
    print("=" * 60)

    results_log.append("\nTEST B: Darknet Listing Price → BTC\n")
    results_log.append("-" * 40 + "\n")

    gc_dark_to_btc = grangercausalitytests(
        data[['d_btc', 'd_listing']],
        maxlag=max_lag,
        verbose=False
    )

    any_significant_b = False
    for lag in range(1, max_lag + 1):
        f_stat = gc_dark_to_btc[lag][0]['ssr_ftest'][0]
        p_val = gc_dark_to_btc[lag][0]['ssr_ftest'][1]
        significant = p_val < 0.05
        if significant:
            any_significant_b = True
        symbol = "✓ SIGNIFICANT" if significant else "✗ not significant"
        print(f"  Lag {lag}: F-stat = {f_stat:.4f}, p-value = {p_val:.4f}  {symbol}")
        results_log.append(f"Lag {lag}: F={f_stat:.4f}, p={p_val:.4f}, Significant={significant}\n")

    # --------------------------------------------------------
    # FINAL VERDICT
    # --------------------------------------------------------
    print("\n" + "=" * 60)
    print("FINAL VERDICT")
    print("=" * 60)
    results_log.append("\nFINAL VERDICT\n")
    results_log.append("=" * 60 + "\n")

    if any_significant_a and not any_significant_b:
        verdict = (
            "✓ CLEAN ONE-WAY CAUSALITY CONFIRMED\n"
            "  BTC price Granger-causes darknet listing prices.\n"
            "  Darknet prices do NOT Granger-cause BTC prices.\n"
            "  Vendors actively monitor and respond to BTC market movements."
        )
    elif any_significant_a and any_significant_b:
        verdict = (
            "~ BIDIRECTIONAL CAUSALITY FOUND\n"
            "  Both directions show significance.\n"
            "  BTC and darknet prices influence each other."
        )
    elif not any_significant_a and not any_significant_b:
        verdict = (
            "✗ NO CAUSALITY FOUND\n"
            "  Neither direction shows significance.\n"
            "  BTC and darknet prices appear to move independently."
        )
    else:
        verdict = (
            "~ REVERSE CAUSALITY ONLY\n"
            "  Darknet prices predict BTC but not vice versa.\n"
            "  Unexpected result — review data carefully."
        )

    print(verdict)
    results_log.append(verdict + "\n")

    return any_significant_a, any_significant_b, results_log


def save_results(results_log):
    """Saves Granger results to outputs folder"""
    os.makedirs('outputs', exist_ok=True)
    with open('outputs/granger_results.txt', 'w', encoding='utf-8') as f:
        f.writelines(results_log)
    print("\nResults saved to outputs/granger_results.txt")


if __name__ == "__main__":
    print("=" * 60)
    print("GRANGER CAUSALITY ANALYSIS")
    print("=" * 60)

    # Load data
    agora = load_agora()
    btc = load_btc()
    merged = merge_datasets(agora, btc)

    # Run tests
    sig_a, sig_b, results_log = run_granger_test(merged, max_lag=4)

    # Save results
    save_results(results_log)