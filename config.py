"""
config.py

Central configuration file for the Bitcoin Darknet Analysis project.
All file paths, settings, and color palette variables are defined here
to keep the codebase DRY (Don't Repeat Yourself) and maintainable.

Usage:
    import config
    bg_color = config.BG_COLOR
    data_dir = config.DATA_DIR
"""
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
# ── Chart color palette ──────────────────────────────────
BG_COLOR      = '#060D1F'
CARD_COLOR    = '#0B1829'
TEXT_COLOR    = '#C8DFF0'
SUBTEXT_COLOR = '#4A7A9B'
GRID_COLOR    = '#0D1E35'
CYAN          = '#4FC3F7'
VIOLET        = '#9575CD'
MINT          = '#4DB6AC'
CORAL         = '#F06292'
GOLD          = '#FFB74D'
PINK          = '#FF69B4'