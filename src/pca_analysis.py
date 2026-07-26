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
    """Creates and saves a scree plot"""
    os.makedirs('outputs/charts', exist_ok=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Scree plot
    components = [f'PC{i+1}' for i in range(5)]
    variance = pca.explained_variance_ratio_ * 100
    ax1.bar(components, variance, color='steelblue', edgecolor='navy')
    ax1.set_title('Variance Explained by Each Component', fontsize=13)
    ax1.set_xlabel('Principal Component')
    ax1.set_ylabel('Variance Explained (%)')
    for i, v in enumerate(variance):
        ax1.text(i, v + 0.3, f'{v:.1f}%', ha='center', fontsize=10)

    # Cumulative variance
    cumvar = np.cumsum(variance)
    ax2.plot(components, cumvar, marker='o', color='steelblue', linewidth=2)
    ax2.axhline(y=80, color='red', linestyle='--', alpha=0.7, label='80% threshold')
    ax2.set_title('Cumulative Variance Explained', fontsize=13)
    ax2.set_xlabel('Principal Component')
    ax2.set_ylabel('Cumulative Variance (%)')
    ax2.legend()
    ax2.set_ylim(0, 105)

    plt.tight_layout()
    plt.savefig('outputs/charts/pca_variance.png', dpi=150, bbox_inches='tight')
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