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
import config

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
    """Premium radar/spider chart for DEA efficiency"""
    os.makedirs('outputs/charts', exist_ok=True)

    import matplotlib.patches as mpatches
    from matplotlib.colors import LinearSegmentedColormap

    BG      = config.BG_COLOR
    CARD    = config.CARD_COLOR
    TEXT    = config.TEXT_COLOR
    SUBTEXT = config.SUBTEXT_COLOR
    GRID    = config.GRID_COLOR

    CAT_COLORS = [
        '#4FC3F7',
        '#9575CD',
        '#4DB6AC',
        '#F06292',
        '#81C784',
        '#FFB74D',
        '#4DD0E1',
        '#CE93D8',
        '#80DEEA',
        '#A5D6A7',
    ]

    # Top 6 for radar
    top6 = cat_stats.head(6).copy()

    # Use actual data — scale each axis independently
    # so even small differences become visible
    metrics = ['DEA Score', 'Price Stability',
               'Avg Rating', 'Market Share']

    top6['Price Stability'] = 1 - (
        top6['mean_price'] / top6['mean_price'].max()
    )
    top6['Market Share'] = (
        top6['count'] / top6['count'].max()
    )

    # Scale rating independently within its own range
    # so small real differences become visible
    rating_min = top6['mean_rating'].min()
    rating_max = top6['mean_rating'].max()
    rating_range = rating_max - rating_min
    if rating_range == 0:
        top6['Avg Rating Norm'] = 0.5
    else:
        top6['Avg Rating Norm'] = (
            top6['mean_rating'] - rating_min
        ) / rating_range

    values_dict = {
        cat: [
            row['DEA_Score'],
            row['Price Stability'],
            row['Avg Rating Norm'],
            row['Market Share'],
        ]
        for cat, row in top6.iterrows()
    }

    num_vars = len(metrics)
    angles = np.linspace(0, 2 * np.pi, num_vars,
                         endpoint=False).tolist()
    angles += angles[:1]

    fig = plt.figure(figsize=(18, 9))
    fig.patch.set_facecolor(BG)
    fig.suptitle(
        'DEA Multi-Dimensional Efficiency — Top 6 Categories',
        color=TEXT, fontsize=16, fontweight='bold',
        y=0.98, fontfamily='monospace'
    )

    # ── LEFT: Radar ───────────────────────────────────────
    ax_radar = fig.add_subplot(121, polar=True)
    ax_radar.set_facecolor(CARD)

    # Subtle concentric rings
    for level in [0.25, 0.5, 0.75, 1.0]:
        ring = np.linspace(0, 2*np.pi, 200)
        ax_radar.plot(ring, [level]*200,
                      color=GRID, linewidth=0.6,
                      alpha=0.5, zorder=1)
        if level < 1.0:
            ax_radar.text(np.pi/8, level + 0.04,
                          f'{int(level*100)}%',
                          color=SUBTEXT, fontsize=7,
                          ha='center',
                          fontfamily='monospace')

    # Subtle spokes
    for angle in angles[:-1]:
        ax_radar.plot([angle, angle], [0, 1],
                      color=GRID, linewidth=0.6,
                      alpha=0.4, zorder=1)

    # Plot each category with filled gradient
    for idx, (cat, values) in enumerate(
            values_dict.items()):
        color = CAT_COLORS[idx]
        vals = values + values[:1]

        # Wide outer glow
        ax_radar.plot(angles, vals,
                      color=color, linewidth=8,
                      alpha=0.06, zorder=2)
        ax_radar.plot(angles, vals,
                      color=color, linewidth=4,
                      alpha=0.12, zorder=3)
        # Sharp line
        ax_radar.plot(angles, vals,
                      color=color, linewidth=1.5,
                      alpha=0.95, zorder=4)

        # Gradient fill — two layers for depth
        ax_radar.fill(angles, vals,
                      color=color, alpha=0.04,
                      zorder=2)
        ax_radar.fill(angles, vals,
                      color=color, alpha=0.08,
                      zorder=2)

        # Vertex dots
        for a, v in zip(angles, vals):
            ax_radar.scatter(a, v, color=color,
                             s=30, zorder=5,
                             alpha=0.9,
                             edgecolors=BG,
                             linewidths=0.8)

    # Axis labels
    ax_radar.set_xticks(angles[:-1])
    ax_radar.set_xticklabels(
        metrics, color=TEXT,
        fontsize=11, fontfamily='monospace'
    )
    ax_radar.set_ylim(0, 1.15)
    ax_radar.set_yticks([])
    ax_radar.spines['polar'].set_color(GRID)
    ax_radar.spines['polar'].set_linewidth(0.5)

    # Radar legend
    legend_patches = [
        mpatches.Patch(
            color=CAT_COLORS[i],
            label=cat, alpha=0.85
        )
        for i, cat in enumerate(values_dict.keys())
    ]
    ax_radar.legend(
        handles=legend_patches,
        loc='upper right',
        bbox_to_anchor=(1.5, 1.2),
        facecolor=CARD,
        edgecolor=GRID,
        labelcolor=TEXT,
        fontsize=9,
        title='Categories',
        title_fontsize=9,
        framealpha=0.8
    )

    # ── RIGHT: Ranked bars ────────────────────────────────
    ax_bar = fig.add_subplot(122)
    ax_bar.set_facecolor(CARD)
    ax_bar.set_title('DEA Score Ranking',
                     color=TEXT, fontsize=13,
                     fontweight='bold', pad=14,
                     fontfamily='monospace')

    all_cats  = list(cat_stats.index)
    all_scores = cat_stats['DEA_Score'].values

    for i, (score, color) in enumerate(
            zip(all_scores,
                CAT_COLORS[:len(all_cats)])):

        # Background track
        ax_bar.barh(i, 1.0, color=GRID,
                    height=0.55, alpha=0.3,
                    zorder=1)

        # Glow layers
        ax_bar.barh(i, score, color=color,
                    height=0.55, alpha=0.08,
                    zorder=2)
        ax_bar.barh(i, score, color=color,
                    height=0.4, alpha=0.15,
                    zorder=3)
        # Main bar
        ax_bar.barh(i, score, color=color,
                    height=0.3, alpha=0.85,
                    zorder=4)

        # Value label
        ax_bar.text(
            score + 0.02, i,
            f'{score:.4f}',
            va='center', color=color,
            fontsize=10, fontweight='bold',
            fontfamily='monospace'
        )

    # Frontier line
    ax_bar.axvline(
        x=0.8, color='#4FC3F7',
        linestyle='--', linewidth=1.0,
        alpha=0.4, label='Frontier (≥0.8)'
    )

    ax_bar.set_yticks(range(len(all_cats)))
    ax_bar.set_yticklabels(
        all_cats, color=TEXT,
        fontsize=10, fontfamily='monospace'
    )
    ax_bar.set_xlabel(
        'DEA Efficiency Score',
        color=SUBTEXT, fontsize=10
    )
    ax_bar.tick_params(axis='x',
                       colors=SUBTEXT, labelsize=9)
    ax_bar.set_xlim(0, 1.25)
    ax_bar.xaxis.grid(
        True, color=GRID,
        linewidth=0.4, alpha=0.5, zorder=0
    )
    ax_bar.set_axisbelow(True)
    for spine in ax_bar.spines.values():
        spine.set_color(GRID)
        spine.set_linewidth(0.4)
    ax_bar.legend(
        facecolor=CARD, edgecolor=GRID,
        labelcolor=TEXT, fontsize=10
    )

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(
        'outputs/charts/dea_efficiency.png',
        dpi=180, bbox_inches='tight',
        facecolor=BG
    )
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