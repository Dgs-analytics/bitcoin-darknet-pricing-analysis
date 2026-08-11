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
import matplotlib.pyplot as plt
import config
import warnings
import matplotlib.patches as mpatches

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

    import warnings
    with warnings.catch_warnings():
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

    with warnings.catch_warnings():
     warnings.simplefilter("ignore")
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

    return any_significant_a, any_significant_b, results_log, gc_btc_to_dark, gc_dark_to_btc


def save_results(results_log):
    """Saves Granger results to outputs folder"""
    os.makedirs('outputs', exist_ok=True)
    with open('outputs/granger_results.txt', 'w', encoding='utf-8') as f:
        f.writelines(results_log)
    print("\nResults saved to outputs/granger_results.txt")

def plot_granger(gc_btc_to_dark, gc_dark_to_btc, max_lag=4):
    """Premium Granger causality visualization"""
    os.makedirs('outputs/charts', exist_ok=True)

    BG      = config.BG_COLOR
    CARD    = config.CARD_COLOR
    TEXT    = config.TEXT_COLOR
    SUBTEXT = config.SUBTEXT_COLOR
    GRID    = config.GRID_COLOR
    MINT    = config.MINT
    CORAL   = config.CORAL
    CYAN    = config.CYAN
    VIOLET  = config.VIOLET

    lags = list(range(1, max_lag + 1))

    f_btc  = [gc_btc_to_dark[l][0]['ssr_ftest'][0] for l in lags]
    p_btc  = [gc_btc_to_dark[l][0]['ssr_ftest'][1] for l in lags]
    f_dark = [gc_dark_to_btc[l][0]['ssr_ftest'][0] for l in lags]
    p_dark = [gc_dark_to_btc[l][0]['ssr_ftest'][1] for l in lags]

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.patch.set_facecolor(BG)
    fig.suptitle(
        'Granger Causality Analysis — BTC ↔ Darknet Pricing',
        color=TEXT, fontsize=16, fontweight='bold',
        y=1.02, fontfamily='monospace'
    )

    datasets = [
        ('BTC → Darknet Prices', f_btc, p_btc, MINT, CORAL, axes[0]),
        ('Darknet Prices → BTC', f_dark, p_dark, MINT, CORAL, axes[1]),
    ]

    for title, f_vals, p_vals, sig_color, nonsig_color, ax in datasets:
        ax.set_facecolor(CARD)
        ax.set_title(title, color=TEXT, fontsize=13,
                     fontweight='bold', pad=14,
                     fontfamily='monospace')

        lag_labels = [f'Lag {l}' for l in lags]
        f_max = max(max(f_btc), max(f_dark), 1)

        for i, (lag, f, p) in enumerate(
                zip(lag_labels, f_vals, p_vals)):

            sig = p < 0.05
            color = sig_color if sig else nonsig_color

            # Normalised F-stat width (0-1 scale)
            bar_width = f / f_max

            # Background track
            ax.barh(i, 1.0, color=GRID,
                    height=0.55, alpha=0.4,
                    zorder=1)

            # Glow layers
            for bw, alpha in [(0.03, 0.08), (0.015, 0.15)]:
                ax.barh(i, bar_width + bw,
                        color=color, height=0.65,
                        alpha=alpha, zorder=2)

            # Main bar
            ax.barh(i, bar_width, color=color,
                    height=0.4, alpha=0.85, zorder=3)

            # Dot at end
            ax.scatter(bar_width, i,
                       s=80, color=BG, zorder=5,
                       edgecolors=color,
                       linewidths=2)

            # Lag label left
            ax.text(-0.02, i, lag,
                    va='center', ha='right',
                    color=TEXT, fontsize=10,
                    fontweight='bold',
                    fontfamily='monospace')

            # Stats right
            sig_label = '✓ SIG' if sig else '✗ n.s.'
            ax.text(1.02, i,
                    f'F={f:.2f}  p={p:.4f}  {sig_label}',
                    va='center', ha='left',
                    color=color, fontsize=9,
                    fontweight='bold',
                    fontfamily='monospace')

        # Threshold line at p=0.05 → 1-p=0.95
        ax.axvline(x=0.95, color=CYAN,
                   linestyle='--', linewidth=1.0,
                   alpha=0.4, label='p=0.05 threshold')

        ax.set_xlim(-0.15, 1.0)
        ax.set_ylim(-0.8, len(lags) - 0.2)
        ax.set_yticks([])
        ax.set_xlabel(
            'Normalised F-statistic (higher = stronger effect)',
            color=SUBTEXT, fontsize=10
        )
        ax.tick_params(axis='x', colors=SUBTEXT, labelsize=9)
        ax.xaxis.grid(True, color=GRID,
                      linewidth=0.4, alpha=0.5, zorder=0)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_color(GRID)
            spine.set_linewidth(0.4)

        legend_elements = [
            mpatches.Patch(color=MINT,
                           label='Significant (p < 0.05)',
                           alpha=0.8),
            mpatches.Patch(color=CORAL,
                           label='Not significant (p ≥ 0.05)',
                           alpha=0.8),
        ]
        ax.legend(handles=legend_elements,
                  facecolor=CARD, edgecolor=GRID,
                  labelcolor=TEXT, fontsize=9,
                  loc='lower right')

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig('outputs/charts/granger_causality.png',
                dpi=180, bbox_inches='tight',
                facecolor=BG)
    plt.close()
    print("Chart saved to outputs/charts/granger_causality.png")
if __name__ == "__main__":
    print("=" * 60)
    print("GRANGER CAUSALITY ANALYSIS")
    print("=" * 60)

    # Load data
    agora = load_agora()
    btc = load_btc()
    merged = merge_datasets(agora, btc)

    # Run tests
    sig_a, sig_b, results_log, gc_btc, gc_dark = run_granger_test(merged, max_lag=4)

    # Save results
    save_results(results_log)
    plot_granger(gc_btc, gc_dark, max_lag=4)