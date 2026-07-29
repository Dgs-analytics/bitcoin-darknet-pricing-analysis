# ============================================================
# main.py
# PURPOSE: Runs the entire analysis pipeline in correct order
# Think of this as the restaurant manager who coordinates
# every chef in the kitchen in the right sequence
# ============================================================

import sys
import os

# Add src folder so we can find all our files
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

from data_loader import load_agora, load_btc, merge_datasets
from stationarity_test import run_adf_test, save_results as save_adf
from var_lag_selection import select_lag_order, save_results as save_var, plot_var
from granger_causality import run_granger_test, save_results as save_granger
from pca_analysis import run_pca, plot_variance, save_results as save_pca
from dea_efficiency import run_dea, plot_dea, save_results as save_dea

def check_data_files():
    """Check data files exist before running analysis"""
    missing = []
    if not os.path.exists('data/Agora_Cleaned_Final.xlsx'):
        missing.append('Agora_Cleaned_Final.xlsx')
    if not os.path.exists('data/BTC_Price_Formatted.xlsx'):
        missing.append('BTC_Price_Formatted.xlsx')
    if missing:
        print("\n❌ ERROR: Missing data files:")
        for f in missing:
            print(f"   — {f} not found in data/ folder")
        print("\nPlease add the required files to the data/ folder and try again.")
        sys.exit(1)
    print("✓ Data files verified")

def main():
    check_data_files()
    print("\n" + "=" * 60)
    print("\n" + "=" * 60)
    print("BITCOIN DARKNET PRICING ANALYSIS — FULL PIPELINE")
    print("=" * 60)
    print("Running all analyses in sequence...\n")

    # --------------------------------------------------------
    # STAGE 1: Load and merge data
    # --------------------------------------------------------
    print("\n[1/6] LOADING DATA...")
    print("-" * 40)
    agora = load_agora()
    btc = load_btc()
    merged = merge_datasets(agora, btc)

    # --------------------------------------------------------
    # STAGE 2: Stationarity tests
    # --------------------------------------------------------
    print("\n[2/6] STATIONARITY TESTS (ADF)...")
    print("-" * 40)
    results_log = ["AUGMENTED DICKEY-FULLER RESULTS\n", "=" * 60 + "\n"]

    merged['d_listing'] = merged['Avg_Listing_BTC'].diff()
    merged['d_btc'] = merged['Close (USD)'].diff()

    s1, p1 = run_adf_test(merged['Avg_Listing_BTC'], 'Darknet Price (Level)')
    s2, p2 = run_adf_test(merged['Close (USD)'], 'BTC Price (Level)')
    s3, p3 = run_adf_test(merged['d_listing'].dropna(), 'Darknet Price (1st Diff)')
    s4, p4 = run_adf_test(merged['d_btc'].dropna(), 'BTC Price (1st Diff)')

    results_log.append(f"Darknet Level: p={p1:.4f}, Stationary={s1}\n")
    results_log.append(f"BTC Level: p={p2:.4f}, Stationary={s2}\n")
    results_log.append(f"Darknet 1st Diff: p={p3:.4f}, Stationary={s3}\n")
    results_log.append(f"BTC 1st Diff: p={p4:.4f}, Stationary={s4}\n")
    save_adf("".join(results_log))

    # --------------------------------------------------------
    # STAGE 3: VAR lag selection
    # --------------------------------------------------------
    print("\n[3/6] VAR LAG SELECTION...")
    print("-" * 40)
    optimal_lag, var_results = select_lag_order(merged)
    save_var(optimal_lag, var_results)
    plot_var(var_results)

    # --------------------------------------------------------
    # STAGE 4: Granger causality
    # --------------------------------------------------------
    print("\n[4/6] GRANGER CAUSALITY TEST...")
    print("-" * 40)
    sig_a, sig_b, granger_log, gc_btc, gc_dark = run_granger_test(merged, max_lag=4)
    save_granger(granger_log)
    from granger_causality import plot_granger
    plot_granger(gc_btc, gc_dark, max_lag=4)

    # --------------------------------------------------------
    # STAGE 5: PCA
    # --------------------------------------------------------
    print("\n[5/6] PRINCIPAL COMPONENT ANALYSIS...")
    print("-" * 40)
    pca, loadings, pca_df, scaler = run_pca(agora, btc)
    plot_variance(pca)
    save_pca(loadings)

    # --------------------------------------------------------
    # STAGE 6: DEA
    # --------------------------------------------------------
    print("\n[6/6] DEA EFFICIENCY ANALYSIS...")
    print("-" * 40)
    cat_stats = run_dea(agora, btc)
    plot_dea(cat_stats)
    save_dea(cat_stats)

    # --------------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------------
    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETE")
    print("=" * 60)
    print("\nOutputs saved to outputs/ folder:")
    print("  adf_results.txt      — Stationarity test results")
    print("  var_lag_results.txt  — VAR lag selection results")
    print("  granger_results.txt  — Granger causality results")
    print("  pca_results.txt      — PCA component loadings")
    print("  dea_results.txt      — DEA efficiency scores")
    print("  charts/              — All visualisation charts")
    print("\nCore Finding:")
    if sig_a and not sig_b:
        print("  BTC price Granger-causes darknet listing prices.")
        print("  Reverse causality NOT confirmed.")
        print("  Vendors actively respond to BTC market movements.")


if __name__ == "__main__":
    main()