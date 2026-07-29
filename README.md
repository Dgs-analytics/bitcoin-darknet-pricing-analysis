# Bitcoin Price Influence on Darknet Market Pricing
### A Granger Causality Analysis | BBA Business Analytics Dissertation

---

## Overview

This research investigates whether Bitcoin price fluctuations 
causally influence the pricing of illicit goods and services 
in darknet markets — or whether darknet vendors price 
independently of mainstream cryptocurrency dynamics.

Using 109,098 product listings from the Agora Marketplace 
(2014–2015) combined with Bitcoin OHLCV price data, this 
study applies a three-stage analytical pipeline to test  
causal linkages between mainstream crypto markets and 
underground commerce.

---

## The Core Research Question

> Do darknet marketplace vendors actively reprice their 
> Bitcoin-denominated listings in response to BTC market 
> movements — or do they simply let USD-equivalent value 
> float passively?

---

## Datasets

| Dataset | Source | Size |
|---|---|---|
| Agora Marketplace Listings | Kaggle (scraped 2014–2015) | 109,098 records |
| Bitcoin OHLCV Price Data | Public exchange records | 553 daily observations |

---

## Analytical Pipeline

### Stage 1 — PCA (Dimensionality Reduction)
- Reduced 5 variables into principal components
- PC1: Product Category (loading = 0.7026)
- PC2: Listing Price in BTC (loading = 0.7604)
- PC3: BTC Market Price — purest signal (loading = 0.9227)

### Stage 2 — ADF Stationarity Testing
- Darknet listing price: stationary at level (p = 0.0000)
- BTC close price: non-stationary at level (p = 0.3916)
- BTC price first difference: stationary (p = 0.0000)
- First-differenced series used for causality testing

### Stage 3 — VAR + Granger Causality
- VAR lag selection: AIC=8, BIC=2, HQIC=3 (selected)
- Granger test run at lags 1 through 4

---

## Key Results

## Visualizations

### PCA — Variance Analysis
![PCA Variance](outputs/charts/pca_variance.png)

### DEA — Pricing Efficiency
![DEA Efficiency](outputs/charts/dea_efficiency.png)

### Granger Causality
![Granger Causality](outputs/charts/granger_causality.png)

### VAR Lag Selection
![VAR Lag Selection](outputs/charts/var_lag_selection.png)

### Granger Causality — Core Finding

**BTC price → Darknet listing prices:**

| Lag | F-statistic | p-value | Significant? |
|---|---|---|---|
| 1 | 6.5329 | 0.0113 | YES |
| 2 | 5.5216 | 0.0046 | YES |
| 3 | 3.9792 | 0.0088 | YES |
| 4 | 2.9939 | 0.0199 | YES |

**Darknet listing prices → BTC price (reverse direction):**

| Lag | F-statistic | p-value | Significant? |
|---|---|---|---|
| 1 | 0.0034 | 0.9536 | NO |
| 2 | 0.1959 | 0.8223 | NO |
| 3 | 0.5654 | 0.6384 | NO |
| 4 | 0.9295 | 0.4479 | NO |

**Verdict: Clean one-way causality confirmed.**
BTC price Granger-causes darknet listing prices.
Reverse direction not significant at any lag.

---

### DEA Efficiency Scores by Product Category

| Category | DEA Score | Mean Price (BTC) | Avg Rating |
|---|---|---|---|
| eBooks | 1.0000 | 0.1126 | 4.61 |
| Prescription | 0.3535 | 0.7451 | 4.49 |
| Steroids | 0.2974 | 0.8772 | 4.54 |
| Cannabis | 0.0871 | 1.7960 | 4.62 |
| Psychedelics | 0.0777 | 1.7128 | 4.53 |
| Benzos | 0.0558 | 1.8284 | 4.46 |
| Opioids | 0.0458 | 1.9406 | 4.47 |
| Stimulants | 0.0111 | 2.5685 | 4.43 |
| Ecstasy | 0.0000 | 3.2209 | 4.56 |

---

## How To Run This Project

```bash
# Clone the repository
git clone https://github.com/Dgs-analytics/bitcoin-darknet-pricing-analysis.git

# Install dependencies
pip install -r requirements.txt

# Run full analysis pipeline
python main.py
```

---

## Project Structure 
