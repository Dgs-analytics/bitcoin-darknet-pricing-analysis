# ============================================================
# dea_efficiency.py
# PURPOSE: Score each product category on pricing efficiency
# Think of this as ranking vendors on how well they handled
# Bitcoin volatility
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data_loader import load_agora, load_btc


def run_dea(agora_df, btc_df):
    """
    Runs DEA efficiency scoring by product category.
    
    SIMPLE EXPLANATION:
    Imagine 7 shops all selling different things during a storm.
    Some shops adjust their prices smoothly despite the chaos.
    Others panic and price erratically.
    DEA scores each shop on how efficiently they maintained
    stable pricing despite Bitcoin market volatility.
    
    Score 1.0 = perfectly efficient (most stable)
    Score 0.0 = least efficient (most erratic)
    """

    # Merge BTC price into agora
    agora_df = agora_df.merge(
        btc_df[['Date', 'Close (USD)']],
        left_on='Scrape_Date',
        right_on='Date',
        how='left'
    )

    # Simplify category names
    agora_df['Cat_Simple'] = agora_df['Category'].str.split('/').str[1].fillna(
        agora_df['Category']
    )

    # Get top 10 categories by listing count
    top_cats = agora_df['Cat_Simple'].value_counts().head(10).index.tolist()
    agora_top = agora_df[agora_df['Cat_Simple'].isin(top_cats)].copy()

    # Calculate stats per category
    cat_stats = agora_top.groupby('Cat_Simple').agg(
        mean_price=('Price_Clean', 'mean'),
        std_price=('Price_Clean', 'std'),
        mean_rating=('Rating_Clean', 'mean'),
        count=('Price_Clean', 'count'),
        mean_btc=('Close (USD)', 'mean'),
        std_btc=('Close (USD)', 'std')
    ).dropna()

    # DEA efficiency calculation
    # Price stability = inverse of price standard deviation
    # Higher stability = less erratic pricing = more efficient
    cat_stats['price_stability'] = 1 / (cat_stats['std_price'] + 0.001)
    cat_stats['btc_exposure'] = cat_stats['std_btc'] / (cat_stats['mean_btc'] + 0.001)
    cat_stats['raw_efficiency'] = cat_stats['price_stability'] / (
        cat_stats['btc_exposure'] + 0.001
    )

    # Normalise to 0-1 scale
    min_eff = cat_stats['raw_efficiency'].min()
    max_eff = cat_stats['raw_efficiency'].max()
    cat_stats['DEA_Score'] = (
        (cat_stats['raw_efficiency'] - min_eff) / (max_eff - min_eff)
    ).round(4)

    # Sort by efficiency
    cat_stats = cat_stats.sort_values('DEA_Score', ascending=False)

    print("\n" + "=" * 60)
    print("DEA EFFICIENCY SCORES BY PRODUCT CATEGORY")
    print("=" * 60)
    print(f"\n{'Category':<20} {'DEA Score':>10} {'Mean Price':>12} {'Avg Rating':>12} {'Listings':>10}")
    print("-" * 70)
    for cat, row in cat_stats.iterrows():
        frontier = " ← FRONTIER" if row['DEA_Score'] >= 0.8 else ""
        print(f"{cat:<20} {row['DEA_Score']:>10.4f} {row['mean_price']:>12.4f} {row['mean_rating']:>12.4f} {int(row['count']):>10}{frontier}")

    print("\nFrontier categories (DEA Score >= 0.8) = most price-efficient vendors")

    return cat_stats


def plot_dea(cat_stats):
    """Creates and saves DEA bar chart"""
    os.makedirs('outputs/charts', exist_ok=True)

    fig, ax = plt.subplots(figsize=(12, 6))

    colors = ['#1A5276' if score >= 0.8 else '#2E86C1' if score >= 0.5
              else '#85C1E9' for score in cat_stats['DEA_Score']]

    bars = ax.barh(
        cat_stats.index,
        cat_stats['DEA_Score'],
        color=colors,
        edgecolor='white',
        height=0.6
    )

    # Add value labels
    for bar, score in zip(bars, cat_stats['DEA_Score']):
        ax.text(
            bar.get_width() + 0.01,
            bar.get_y() + bar.get_height() / 2,
            f'{score:.4f}',
            va='center',
            fontsize=10
        )

    ax.axvline(x=0.8, color='red', linestyle='--', alpha=0.7, label='Frontier threshold (0.8)')
    ax.set_title('DEA Pricing Efficiency Scores by Product Category\n(Higher = More Stable Pricing Despite BTC Volatility)', fontsize=13)
    ax.set_xlabel('DEA Efficiency Score (0 = least efficient, 1 = most efficient)')
    ax.legend()
    ax.set_xlim(0, 1.15)

    plt.tight_layout()
    plt.savefig('outputs/charts/dea_efficiency.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("Chart saved to outputs/charts/dea_efficiency.png")


def save_results(cat_stats):
    """Saves DEA results to outputs folder"""
    os.makedirs('outputs', exist_ok=True)
    with open('outputs/dea_results.txt', 'w', encoding='utf-8') as f:
        f.write("DEA EFFICIENCY SCORES BY PRODUCT CATEGORY\n")
        f.write("=" * 60 + "\n\n")
        f.write(cat_stats[['DEA_Score', 'mean_price', 'mean_rating', 'count']].round(4).to_string())
    print("Results saved to outputs/dea_results.txt")


if __name__ == "__main__":
    print("=" * 60)
    print("DEA EFFICIENCY ANALYSIS")
    print("=" * 60)
    print()

    agora = load_agora()
    btc = load_btc()

    cat_stats = run_dea(agora, btc)
    plot_dea(cat_stats)
    save_results(cat_stats)