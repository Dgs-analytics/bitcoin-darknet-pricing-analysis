# ============================================================
# config.py
# Central configuration — all paths and settings in one place
# ============================================================

import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data paths
DATA_DIR = os.path.join(BASE_DIR, 'data')
AGORA_FILE = os.path.join(DATA_DIR, 'Agora_Cleaned_Final.xlsx')
BTC_FILE = os.path.join(DATA_DIR, 'BTC_Price_Formatted.xlsx')
AGORA_SHEET = 'Clean Market Data'

# Output paths
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs')
CHARTS_DIR = os.path.join(OUTPUT_DIR, 'charts')

# Analysis settings
GRANGER_MAX_LAG = 4
VAR_MAX_LAGS = 10
DEA_TOP_CATEGORIES = 10
PCA_COMPONENTS = 5
SIGNIFICANCE_LEVEL = 0.05
OUTLIER_THRESHOLD_BTC = 100

# Chart settings
CHART_DPI = 180
CHART_BG_COLOR = '#060D1F'