# ============================================================
# pca_analysis.py
# PURPOSE: Simplify 5 variables into principal components
# Think of this as finding the hidden patterns in your data
# ============================================================

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import sys
import os
import config

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data_loader import load_agora, load_btc


def run_pca(agora_df, btc_df):
    """
    Runs PCA on the combined dataset.
    
    SIMPLE EXPLANATION:
    Imagine you have 5 different measurements of the same thing.
    PCA finds the 2-3 most important patterns hiding inside
    all 5 measurements combined — reducing complexity without
    losing the important information.
    """

    # Merge BTC price into agora by date
    agora_df = agora_df.merge(
        btc_df[['Date', 'Close (USD)']],
        left_on='Scrape_Date',
        right_on='Date',
        how='left'
    )

    # Encode categorical columns as numbers
    agora_df['Origin_Code'] = agora_df['Origin'].astype('category').cat.codes
    agora_df['Category_Code'] = agora_df['Category'].astype('category').cat.codes

    # Select the 5 features for PCA
    features = ['Price_Clean', 'Rating_Clean', 'Origin_Code',
                'Category_Code', 'Close (USD)']
    feature_labels = ['Price (BTC)', 'Vendor Rating',
                      'Origin Country', 'Product Category', 'BTC Price (USD)']

    pca_df = agora_df[features].dropna()
    print(f"PCA input: {len(pca_df):,} records with {len(features)} features")

    # Standardise — put all variables on same scale
    scaler = StandardScaler()
    scaled = scaler.fit_transform(pca_df)

    # Run PCA
    pca = PCA(n_components=5)
    pca.fit(scaled)

    # Results
    print("\n" + "=" * 60)
    print("PCA RESULTS")
    print("=" * 60)

    print("\nExplained Variance per Component:")
    for i, var in enumerate(pca.explained_variance_ratio_):
        cumvar = sum(pca.explained_variance_ratio_[:i+1])
        bar = "█" * int(var * 100)
        print(f"  PC{i+1}: {var*100:.2f}% | Cumulative: {cumvar*100:.2f}% {bar}")

    print("\nEigenvalues:")
    for i, ev in enumerate(pca.explained_variance_):
        print(f"  PC{i+1}: {ev:.4f}")

    print("\nComponent Loadings (which variables drive each PC):")
    loadings = pd.DataFrame(
        pca.components_.T,
        index=feature_labels,
        columns=[f'PC{i+1}' for i in range(5)]
    )
    print(loadings.round(4))

    print("\nInterpretation:")
    for pc in ['PC1', 'PC2', 'PC3']:
        dominant = loadings[pc].abs().idxmax()
        val = loadings[pc][dominant]
        direction = "positively" if val > 0 else "negatively"
        print(f"  {pc} is dominated by '{dominant}' ({direction}, loading={val:.4f})")

    return pca, loadings, pca_df, scaler

def plot_variance(pca):
    """Premium dashboard styled PCA visualization"""
    os.makedirs('outputs/charts', exist_ok=True)

    BG      = config.BG_COLOR
    CARD    = config.CARD_COLOR
    CYAN    = config.CYAN
    VIOLET  = config.VIOLET
    MINT    = config.MINT
    CORAL   = config.CORAL
    PINK    = config.PINK
    TEXT    = config.TEXT_COLOR
    SUBTEXT = config.SUBTEXT_COLOR
    GRID    = config.GRID_COLOR

    components = [f'PC{i+1}' for i in range(5)]
    bar_colors = [CYAN, VIOLET, MINT, CORAL, PINK]
    variance   = pca.explained_variance_ratio_ * 100
    cumvar     = np.cumsum(variance)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    fig.patch.set_facecolor(BG)
    fig.suptitle(
        'Principal Component Analysis — Agora Darknet Market',
        color=TEXT, fontsize=16, fontweight='bold', y=1.02,
        fontfamily='monospace'
    )

    # ── LEFT: Gradient bars with glow ─────────────────────
    ax1.set_facecolor(CARD)
    ax1.set_title('Variance Explained per Component',
                  color=TEXT, fontsize=12, fontweight='bold',
                  pad=14, fontfamily='monospace')

    for i, (var, color) in enumerate(zip(variance, bar_colors)):
        # Dark to color gradient bar
        grad = np.linspace(0.2, 1.0, 256).reshape(256, 1)
        cmap = plt.cm.colors.LinearSegmentedColormap.from_list(
            '', ['#060D1F', color])
        ax1.imshow(grad, extent=[i-0.32, i+0.32, 0, var],
                   aspect='auto', origin='lower',
                   cmap=cmap, alpha=0.95, zorder=2)

        # Outer glow — wide faint line
        ax1.plot([i-0.32, i+0.32], [var, var],
                 color=color, linewidth=8,
                 alpha=0.2, zorder=3, solid_capstyle='round')
        # Mid glow
        ax1.plot([i-0.32, i+0.32], [var, var],
                 color=color, linewidth=4,
                 alpha=0.4, zorder=3, solid_capstyle='round')
        # Sharp top edge
        ax1.plot([i-0.32, i+0.32], [var, var],
                 color=color, linewidth=1.5,
                 alpha=1.0, zorder=4, solid_capstyle='round')

        # Value label with matching color
        ax1.text(i, var + 0.5, f'{var:.1f}%',
                 ha='center', color=color,
                 fontsize=11, fontweight='bold',
                 fontfamily='monospace', zorder=5)

    ax1.set_xticks(range(5))
    ax1.set_xticklabels(components, color=TEXT,
                        fontsize=11, fontfamily='monospace')
    ax1.set_ylabel('Variance Explained (%)',
                   color=SUBTEXT, fontsize=10)
    ax1.tick_params(axis='y', colors=SUBTEXT, labelsize=9)
    ax1.set_xlim(-0.6, 4.6)
    ax1.set_ylim(0, max(variance) + 5)
    ax1.yaxis.grid(True, color=GRID,
                   linewidth=0.5, alpha=0.8, zorder=0)
    ax1.set_axisbelow(True)
    for spine in ax1.spines.values():
        spine.set_color(GRID)
        spine.set_linewidth(0.5)

    # ── RIGHT: Atmospheric area + glowing line ─────────────
    ax2.set_facecolor(CARD)
    ax2.set_title('Cumulative Variance Explained',
                  color=TEXT, fontsize=12, fontweight='bold',
                  pad=14, fontfamily='monospace')

    x = np.arange(len(components))
    x_smooth = np.linspace(0, len(components)-1, 300)
    cumvar_smooth = np.interp(x_smooth, x, cumvar)

    # Deep atmospheric fills — layered
    ax2.fill_between(x_smooth, cumvar_smooth,
                     alpha=0.03, color=CYAN, zorder=1)
    ax2.fill_between(x_smooth, cumvar_smooth * 0.95,
                     alpha=0.05, color=CYAN, zorder=1)
    ax2.fill_between(x_smooth, cumvar_smooth * 0.85,
                     alpha=0.07, color=VIOLET, zorder=1)
    ax2.fill_between(x_smooth, cumvar_smooth * 0.6,
                     alpha=0.10, color=VIOLET, zorder=1)
    ax2.fill_between(x_smooth, cumvar_smooth * 0.3,
                     alpha=0.15, color=VIOLET, zorder=1)

    # Glowing line — 3 layers
    for lw, alpha in [(10, 0.05), (5, 0.15), (2, 0.5), (1, 1.0)]:
        ax2.plot(x_smooth, cumvar_smooth,
                 color=CYAN, linewidth=lw,
                 alpha=alpha, zorder=2)

    # 80% threshold
    ax2.axhline(y=80, color=CORAL, linestyle='--',
                linewidth=1.2, alpha=0.7, zorder=3,
                label='80% threshold')

    # Data points with glow
    for xi, yi in zip(x, cumvar):
        # Outer glow dot
        ax2.scatter(xi, yi, color=CYAN, s=200,
                    alpha=0.15, zorder=4)
        # Inner dot
        ax2.scatter(xi, yi, color=BG, s=60,
                    zorder=5, edgecolors=VIOLET,
                    linewidths=2)
        ax2.text(xi + 0.05, yi + 2.8, f'{yi:.1f}%',
                 ha='center', color=TEXT,
                 fontsize=10, fontweight='bold',
                 fontfamily='monospace')

    ax2.set_xticks(x)
    ax2.set_xticklabels(components, color=TEXT,
                        fontsize=11, fontfamily='monospace')
    ax2.set_ylabel('Cumulative Variance (%)',
                   color=SUBTEXT, fontsize=10)
    ax2.tick_params(axis='y', colors=SUBTEXT, labelsize=9)
    ax2.set_ylim(0, 118)
    ax2.yaxis.grid(True, color=GRID,
                   linewidth=0.5, alpha=0.8, zorder=0)
    for spine in ax2.spines.values():
        spine.set_color(GRID)
        spine.set_linewidth(0.5)
    ax2.legend(facecolor=CARD, edgecolor=GRID,
               labelcolor=TEXT, fontsize=10)

    plt.tight_layout()
    plt.savefig('outputs/charts/pca_variance.png', dpi=180,
                bbox_inches='tight', facecolor=BG)
    plt.close()
    print("Chart saved to outputs/charts/pca_variance.png")

def save_results(loadings):
    """Saves PCA results to outputs folder"""
    os.makedirs('outputs', exist_ok=True)
    with open('outputs/pca_results.txt', 'w', encoding='utf-8') as f:
        f.write("PCA RESULTS\n")
        f.write("=" * 60 + "\n\n")
        f.write("Component Loadings:\n")
        f.write(loadings.round(4).to_string())
    print("Results saved to outputs/pca_results.txt")


if __name__ == "__main__":
    print("=" * 60)
    print("PRINCIPAL COMPONENT ANALYSIS (PCA)")
    print("=" * 60)
    print()

    agora = load_agora()
    btc = load_btc()

    pca, loadings, pca_df, scaler = run_pca(agora, btc)
    plot_variance(pca)
    save_results(loadings)