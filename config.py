"""
Configuration settings for the Financial Analyst system
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.3"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "2000"))

# API Keys
ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")

# Task Types
TASK_TYPES = {
    "financial_summary": "Extract and summarize financial metrics and performance",
    "risk_analysis": "Analyze risks, sentiment, and tone in reports",
    "kpi_extraction": "Extract KPIs and create visualizations"
}

# Output Directories
OUTPUT_DIR = "output"
CHARTS_DIR = os.path.join(OUTPUT_DIR, "charts")
REPORTS_DIR = os.path.join(OUTPUT_DIR, "reports")
DATA_DIR = "data"

# Create directories if they don't exist
for directory in [OUTPUT_DIR, CHARTS_DIR, REPORTS_DIR, DATA_DIR]:
    os.makedirs(directory, exist_ok=True)

# Risk Keywords
RISK_KEYWORDS = [
    "risk", "uncertainty", "volatile", "litigation", "regulatory",
    "competitive", "disruption", "threat", "challenge", "adverse",
    "decline", "loss", "default", "bankruptcy", "downturn"
]

# KPI Categories
KPI_CATEGORIES = {
    "profitability": ["revenue", "profit", "margin", "ebitda", "eps", "roi", "roa", "roe"],
    "liquidity": ["cash flow", "working capital", "current ratio", "quick ratio"],
    "efficiency": ["asset turnover", "inventory turnover", "receivables turnover"],
    "leverage": ["debt to equity", "interest coverage", "debt ratio"],
    "growth": ["revenue growth", "earnings growth", "market share"]
}
