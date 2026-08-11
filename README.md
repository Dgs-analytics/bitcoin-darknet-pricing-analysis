# Bitcoin Price Influence on Darknet Market Pricing
### A Granger Causality Analysis

---

## What This Project Is About

I wanted to answer a question nobody was really asking: **Do darknet vendors actually care about Bitcoin prices?**

Think about it — when Bitcoin crashes 50%, do vendors on darknet markets reprice instantly? Or do they not care? It seems like an obvious question but nobody had actually measured it.

So I built this analysis using 109,098 product listings from Agora Marketplace (2014-2015) and Bitcoin price data to test whether vendors are actually watching the Bitcoin market and adjusting their prices accordingly.

---

## The Simple Question

> When Bitcoin price moves, do darknet vendors reprice their listings in response — or do they ignore it?

---

## The Data

- **Agora Marketplace:** 109,098 product listings (2014–2015)
- **Bitcoin prices:** 553 daily observations from the same period
- **Overlap:** 206 days with both datasets available

---

## How I Analyzed It

**Step 1 — PCA (Simplifying the data)**
I had 5 different variables. PCA helped me find which ones actually mattered. Turns out BTC market price is the strongest signal.

**Step 2 — ADF Test (Is the data stationary?)**
For time series analysis to work, the data has to be stable. BTC price wasn't stable as-is, so I had to use daily changes instead.

**Step 3 — Granger Causality (The actual test)**
This tests one key question: Does knowing Bitcoin's history help predict darknet prices better than darknet history alone?

---

## What I Found

### The Core Result: BTC Causally Predicts Darknet Prices

When I ran Granger Causality tests at different time lags:

**BTC price → Darknet prices:**
- Lag 1: F=6.53, p=0.0113 ✓ Significant
- Lag 2: F=5.52, p=0.0046 ✓ Significant  
- Lag 3: F=3.98, p=0.0088 ✓ Significant
- Lag 4: F=2.99, p=0.0199 ✓ Significant

**Darknet prices → BTC (reverse test):**
- All lags: p > 0.45 ✗ Not significant

**What this means:** Vendors are definitely watching Bitcoin. When BTC price moves, darknet vendor pricing responds within 1-4 days. But darknet pricing doesn't influence Bitcoin at all — it's a one-way street.

Darknet vendors are more commercially rational than people assume.

---

## Additional Analysis

### Which Product Categories Handle Price Volatility Best?

I ran DEA efficiency analysis to see which product categories maintained stable pricing despite Bitcoin's volatility:

| Category | Efficiency Score |
|---|---|
| eBooks | 1.0000 (perfect) |
| Prescription Drugs | 0.3535 |
| Steroids | 0.2974 |
| Cannabis | 0.0871 |
| Ecstasy | 0.0000 (least stable) |

**Why eBooks dominate:** They're digital products with zero physical costs. When Bitcoin crashes, an eBook vendor just changes a number. A drug vendor has already spent money on physical inventory and gets hit hard. Plus information is always in demand regardless of crypto cycles.

---

## See the Analysis

![PCA Variance](outputs/charts/pca_variance.png)
![DEA Efficiency](outputs/charts/dea_efficiency.png)
![Granger Causality](outputs/charts/granger_causality.png)
![VAR Lag Selection](outputs/charts/var_lag_selection.png)

---

## Run This Yourself

```bash
# Clone it
git clone https://github.com/Dgs-analytics/bitcoin-darknet-pricing-analysis.git

# Install dependencies
pip install -r requirements.txt

# Run the full analysis
python main.py
```

All outputs — charts, results tables, detailed logs — go into the `outputs/` folder.

---

## Technical Details

**Languages:** Python  
**Key libraries:** Pandas, NumPy, Statsmodels, Scikit-learn, Matplotlib  
**Analysis methods:** PCA, ADF Stationarity Test, VAR Model, Granger Causality, DEA Efficiency Scoring  
**Data period:** January 2014 — July 2015

---

## Limitations

- Dataset covers 2014–2015 only — pre-Monero, pre-major law enforcement takedowns
- 44.3% of listings had no declared destination — geographic analysis incomplete
- Scrape price ≠ actual transaction price
- Granger establishes temporal precedence, not structural causation
- Only 206 overlapping days of data

---

## What I Learned

Most research ignores the back of the market and focuses on the front. The darknet isn't lawless chaos — it's an economy with real pricing dynamics and rational actors. Capital is not a guarantee; understanding how markets actually work is.

See [INSIGHTS.md](INSIGHTS.md) for deeper analysis and my full thinking process.