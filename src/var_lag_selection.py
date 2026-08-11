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
import matplotlib.pyplot as plt
import config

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

def plot_var(lag_results):
    """Premium VAR lag selection chart"""
    os.makedirs('outputs/charts', exist_ok=True)

    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches

    BG      = config.BG_COLOR
    CARD    = config.CARD_COLOR
    TEXT    = config.TEXT_COLOR
    SUBTEXT = config.SUBTEXT_COLOR
    GRID    = config.GRID_COLOR
    CYAN    = config.CYAN
    CORAL   = config.CORAL
    MINT    = config.MINT

    lags = list(range(0, 11))

    aic_vals  = [lag_results.ics['aic'][i]  for i in lags]
    bic_vals  = [lag_results.ics['bic'][i]  for i in lags]
    hqic_vals = [lag_results.ics['hqic'][i] for i in lags]

    opt_aic  = lag_results.aic
    opt_bic  = lag_results.bic
    opt_hqic = lag_results.hqic

    fig, ax = plt.subplots(figsize=(16, 7))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(CARD)

    fig.suptitle(
        'VAR Lag Order Selection — Information Criteria',
        color=TEXT, fontsize=16, fontweight='bold',
        y=1.01, fontfamily='monospace'
    )

    lines = [
        ('AIC',  aic_vals,  CYAN,  opt_aic,  '--'),
        ('BIC',  bic_vals,  CORAL, opt_bic,  '-.'),
        ('HQIC', hqic_vals, MINT,  opt_hqic, '-'),
    ]

    y_all = aic_vals + bic_vals + hqic_vals
    y_min = min(y_all) - 0.05
    y_max = max(y_all) + 0.12

    for label, vals, color, opt_lag, style in lines:
        # Glow
        for lw, alpha in [(8, 0.04), (4, 0.10)]:
            ax.plot(lags, vals, color=color,
                    linewidth=lw, alpha=alpha,
                    zorder=2, linestyle=style)
        # Main line
        ax.plot(lags, vals, color=color,
                linewidth=1.8, alpha=0.9,
                zorder=3, linestyle=style,
                label=f'{label}  —  optimal lag = {opt_lag}')

        # Small data points
        ax.scatter(lags, vals, color=color,
                   s=30, zorder=4, alpha=0.6,
                   edgecolors=BG, linewidths=0.8)

        # Optimal point — glowing circle
        opt_val = vals[opt_lag]
        ax.scatter(opt_lag, opt_val,
                   color=color, s=300,
                   alpha=0.15, zorder=5)
        ax.scatter(opt_lag, opt_val,
                   color=BG, s=80, zorder=6,
                   edgecolors=color, linewidths=2.5)

        # Clean label above optimal point
        # Offset each label differently to avoid overlap
        offsets = {'AIC': 0.055, 'BIC': 0.055, 'HQIC': 0.055}
        ax.annotate(
            f'{label} min\nlag={opt_lag}',
            xy=(opt_lag, opt_val),
            xytext=(opt_lag + 0.4, opt_val + offsets[label]),
            color=color, fontsize=8.5,
            fontweight='bold', fontfamily='monospace',
            arrowprops=dict(
                arrowstyle='-',
                color=color, alpha=0.4,
                lw=0.8
            ),
            zorder=7
        )

    # Selected lag line
    selected_val = hqic_vals[opt_hqic]
    ax.axvline(x=opt_hqic, color=MINT,
               linestyle='--', linewidth=1.0,
               alpha=0.35, zorder=1)

    # Selected lag label at top
    ax.text(opt_hqic, y_max - 0.02,
            f'Selected\nLag = {opt_hqic}',
            color=MINT, fontsize=9,
            fontweight='bold',
            fontfamily='monospace',
            ha='center', va='top',
            bbox=dict(boxstyle='round,pad=0.3',
                      facecolor=CARD,
                      edgecolor=MINT,
                      alpha=0.7,
                      linewidth=0.8))

    ax.set_xlim(-0.3, 10.5)
    ax.set_ylim(y_min, y_max)
    ax.set_xlabel('Lag Order', color=SUBTEXT, fontsize=11)
    ax.set_ylabel('Information Criterion Score',
                  color=SUBTEXT, fontsize=11)
    ax.set_xticks(lags)
    ax.set_xticklabels([str(l) for l in lags],
                       color=TEXT, fontsize=10,
                       fontfamily='monospace')
    ax.tick_params(axis='y', colors=SUBTEXT, labelsize=9)
    ax.yaxis.grid(True, color=GRID,
                  linewidth=0.4, alpha=0.5, zorder=0)
    ax.xaxis.grid(True, color=GRID,
                  linewidth=0.3, alpha=0.3, zorder=0)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(GRID)
        spine.set_linewidth(0.4)

    ax.legend(facecolor=CARD, edgecolor=GRID,
              labelcolor=TEXT, fontsize=10,
              loc='upper right',
              framealpha=0.8)

    plt.tight_layout(rect=[0, 0, 1, 0.97])
    plt.savefig('outputs/charts/var_lag_selection.png',
                dpi=180, bbox_inches='tight',
                facecolor=BG)
    plt.close()
    print("Chart saved to outputs/charts/var_lag_selection.png")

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
    plot_var(results)

    print(f"\nThis lag value ({optimal_lag}) will be used in Granger Causality testing.")