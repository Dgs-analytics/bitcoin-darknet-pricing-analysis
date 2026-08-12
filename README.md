# Bitcoin Darknet Pricing Analysis
## Understanding Vendor Behavior Across 206 Days of Market Data

### Research Question
**Do vendors on darknet marketplaces systematically respond to Bitcoin price movements, and if so, with what strength and delay?**

---

## Executive Summary

Using Granger Causality testing on 206 overlapping days of marketplace and Bitcoin data, I found **clean one-way causality**: Bitcoin price movements predict darknet listing prices within 1-4 day windows, but darknet prices do NOT predict Bitcoin prices.

**Core Finding**: Vendors monitor Bitcoin volatility and adjust their prices reactively. This is measurable, systematic, and economically rational.

---

## The Question

When Bitcoin crashes 50%, do darknet vendors reprice instantly? Or do they not care? 

I built this analysis to answer that with data instead of assumptions.

---

## Dataset

- **Agora Marketplace:** 109,098 product listings (2014–2015)
- **Bitcoin prices:** 553 daily observations
- **Overlapping trading days:** 206

---

## How I Analyzed It

**Step 1 — Stationarity Testing (ADF)**
Time-series regression requires stable data. Bitcoin prices trend over time (non-stationary), so I used daily changes instead.

**Step 2 — VAR Lag Selection**
Found optimal lag window = 3 days. This represents how fast vendors absorb information from the market.

**Step 3 — Granger Causality**
The core test: Does knowing Bitcoin's history predict darknet prices better than darknet history alone?

---

## Key Findings

### Finding 1: Bitcoin Predicts Darknet Prices (1-4 Days)

| Lag | F-Statistic | p-value | Significant? |
|---|---|---|---|
| Lag 1 | 6.5329 | 0.0113 | ✓ YES |
| Lag 2 | 5.5216 | 0.0046 | ✓ YES |
| Lag 3 | 3.9792 | 0.0088 | ✓ YES |
| Lag 4 | 2.9939 | 0.0199 | ✓ YES |

**Interpretation:** All lags significant at p<0.05. Vendors respond to Bitcoin price movements within 1-4 days.

### Finding 2: Zero Reverse Causality

| Lag | F-Statistic | p-value | Significant? |
|---|---|---|---|
| Lag 1 | 0.0034 | 0.9536 | ✗ NO |
| Lag 2 | 0.1959 | 0.8223 | ✗ NO |
| Lag 3 | 0.5654 | 0.6384 | ✗ NO |
| Lag 4 | 0.9295 | 0.4479 | ✗ NO |

**Interpretation:** Darknet prices don't predict Bitcoin. Vendors are price-takers, not price-makers. Clean one-way causality.

### Finding 3: Product Category Matters (6-Fold Variance)

| Category | DEA Efficiency Score | Why |
|---|---|---|
| eBooks | 1.0000 | Digital products, zero marginal cost, repricing is frictionless |
| Prescription | 0.3535 | Physical goods, real inventory costs |
| Cannabis | 0.0871 | High volatility spillover to pricing |
| Ecstasy | 0.0000 | Physical goods, constrained supply, vendors eat losses |

**Interpretation:** Business model matters more than market conditions. Information products are naturally stable; physical products are volatile.

### Finding 4: Pricing Is Multi-Dimensional

PCA revealed that no single factor dominates pricing. Five dimensions matter roughly equally:
- Product category conventions
- Local currency exposure (how much BTC they need)
- Macro volatility awareness
- Vendor positioning (reputation, risk premium)
- Market factors (supply, demand, competition)

Vendors don't have a "pricing formula." They make simultaneous multi-factor decisions.

### Finding 5: 3-Day Planning Horizon

VAR lag selection identified 3 days as the optimal window. This represents the time for information to filter through (Bitcoin news → market price → vendor awareness → repricing). Beyond 3 days, older data becomes noise.

---

## See The Analysis

![PCA Variance](outputs/charts/pca_variance.png)
![DEA Efficiency](outputs/charts/dea_efficiency.png)
![Granger Causality](outputs/charts/granger_causality.png)
![VAR Lag Selection](outputs/charts/var_lag_selection.png)

---

## What This Means

**For Markets:** Economic rationality persists even outside formal institutions. Darknet vendors aren't chaotic — they're strategic actors responding to signals.

**For Business:** Any marketplace with volatile input costs will show similar 2-4 day repricing cycles. This is a universal pattern, not unique to darknet markets.

**For Regulation:** Bitcoin price volatility affects darknet pricing within 1-4 days. This is an indirect policy lever.

---

## Run This Yourself

```bash
git clone https://github.com/Dgs-analytics/bitcoin-darknet-pricing-analysis.git
pip install -r requirements.txt
python main.py
```

All charts, tables, and detailed results go into `outputs/`.

---

## Technical Stack

Python (Pandas, NumPy, Statsmodels) | Matplotlib | GitHub

**Methods:** PCA | Granger Causality | ADF Stationarity Test | VAR Lag Selection | DEA Efficiency Scoring

**Data Period:** January 2014 — July 2015

---

## Limitations

- Dataset ends July 2015 — predates Monero and modern darknet evolution
- 44% of listings missing destination data — geographic analysis incomplete
- Scraped prices ≠ actual transaction prices
- Granger establishes temporal precedence, not structural causation
- 206 overlapping days — relatively short for time-series analysis

---

## My Thinking Process

See [INSIGHTS.md](INSIGHTS.md) for deeper analysis, unexpected findings, and how this research changed my thinking about markets.

---

## License

MIT License
