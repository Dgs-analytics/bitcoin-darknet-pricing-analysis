# Bitcoin Price Influence on Darknet Market Pricing
### A Granger Causality Analysis

### Research Question
**Do vendors on darknet marketplaces systematically respond to Bitcoin price movements, and if so, with what strength and delay?**

---

## Executive Summary

I ran Granger Causality testing on 206 overlapping days of marketplace and Bitcoin data. Here's what I found: **Bitcoin price movements clearly predict darknet listing prices within 1-4 day windows, but darknet prices do NOT predict Bitcoin prices back.**

**The core insight**: Vendors actively monitor Bitcoin volatility and adjust their prices in response. It happens consistently, it's statistically measurable, and it makes economic sense.

---

## The Question

When Bitcoin crashes 50%, do darknet vendors panic and reprice everything right away? Or do they just ignore it and keep things as is?

I decided to answer that with actual data instead of guessing.

---

## Dataset

- **Agora Marketplace:** 109,098 product listings (2014–2015)
- **Bitcoin prices:** 553 daily observations
- **Overlapping trading days:** 206

---

## How I Analyzed It

**Step 1 — Stationarity Testing (ADF)**
Time-series analysis works best with stable data. Bitcoin prices trend over time (non-stationary), so I worked with daily changes instead of raw prices.

**Step 2 — VAR Lag Selection**
I tested different time windows and found 3 days was optimal. This tells me how quickly vendors absorb market information and act on it.

**Step 3 — Granger Causality**
The key question: Does knowing Bitcoin's price history help me predict darknet prices better than knowing just darknet prices alone?

---

## Key Findings

### Finding 1: Bitcoin Predicts Darknet Prices (1-4 Days)

| Lag | F-Statistic | p-value | Significant? |
|---|---|---|---|
| Lag 1 | 6.5329 | 0.0113 | ✓ YES |
| Lag 2 | 5.5216 | 0.0046 | ✓ YES |
| Lag 3 | 3.9792 | 0.0088 | ✓ YES |
| Lag 4 | 2.9939 | 0.0199 | ✓ YES |

**Interpretation:** All lags are statistically significant at p<0.05. Vendors respond to Bitcoin price movements within 1-4 days.

### Finding 2: Zero Reverse Causality

| Lag | F-Statistic | p-value | Significant? |
|---|---|---|---|
| Lag 1 | 0.0034 | 0.9536 | ✗ NO |
| Lag 2 | 0.1959 | 0.8223 | ✗ NO |
| Lag 3 | 0.5654 | 0.6384 | ✗ NO |
| Lag 4 | 0.9295 | 0.4479 | ✗ NO |

**Interpretation:** Darknet prices don't predict Bitcoin. Vendors are price-takers, not price-makers. This is clean, one-way causality.

### Finding 3: Product Category Matters (6-Fold Variance)

| Category | DEA Efficiency Score | Why |
|---|---|---|
| eBooks | 1.0000 | Digital products with zero marginal cost, repricing is easy |
| Prescription | 0.3535 | Physical goods with real inventory costs |
| Cannabis | 0.0871 | High volatility spillover creates pricing pressure |
| Ecstasy | 0.0000 | Physical goods with constrained supply, vendors absorb losses |

**Interpretation:** What you're selling matters more than external market conditions. Digital products price easily; physical products don't.

### Finding 4: Pricing Is Multi-Dimensional

PCA showed that no single factor dominates how vendors price. Five dimensions all matter about equally:
- Product category conventions
- Local currency exposure (how much Bitcoin they need to hold)
- Macro volatility awareness
- Vendor positioning (reputation, risk premium)
- Market factors (supply, demand, competition)

Vendors don't follow one pricing formula. They're juggling multiple considerations at once.

### Finding 5: 3-Day Planning Horizon

VAR lag selection pointed to 3 days as the optimal window. This represents how long it takes for information to flow through the system: Bitcoin news hits the market, vendors become aware, they reprice. After 3 days, older Bitcoin data becomes just noise.

---

## See The Analysis

![PCA Variance](outputs/charts/pca_variance.png)
![DEA Efficiency](outputs/charts/dea_efficiency.png)
![Granger Causality](outputs/charts/granger_causality.png)
![VAR Lag Selection](outputs/charts/var_lag_selection.png)

---

## What This Means

**For Markets:** Economic rationality exists outside formal institutions too. Darknet vendors aren't chaotic or irrational — they're strategic actors who respond to market signals.

**For Business:** Any marketplace with volatile input costs shows similar 2-4 day repricing cycles. This isn't unique to darknet markets; it's a universal pattern.

**For Regulation:** Bitcoin price volatility affects darknet pricing within days. That represents an indirect policy lever if ever needed.

---

## Run This Yourself

```bash
git clone https://github.com/Dgs-analytics/bitcoin-darknet-pricing-analysis.git
pip install -r requirements.txt
python main.py
```

All charts, tables, and detailed results end up in `outputs/`.

---

## Technical Stack

Python (Pandas, NumPy, Statsmodels) | Matplotlib | GitHub

**Methods:** PCA | Granger Causality | ADF Stationarity Test | VAR Lag Selection | DEA Efficiency Scoring

**Data Period:** January 2014 — July 2015

---

## Limitations

- Dataset ends July 2015 — predates Monero and how darknet markets evolved since then
- 44% of listings missing destination data — geographic analysis fell short
- Scraped prices on websites aren't the same as actual transaction prices
- Granger Causality shows timing precedence, not the actual mechanism behind it
- 206 overlapping days is short for time-series analysis — ideally I'd have 2-3 years

---

## My Thinking Process

See [INSIGHTS.md](INSIGHTS.md) for deeper analysis of unexpected findings and how this research shaped how I think about markets.

## Contact [dgs.analytics@proton.me]

---

## License

MIT License
