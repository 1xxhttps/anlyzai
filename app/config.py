import os
from dotenv import load_dotenv
load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_TELEGRAM_ID", "0") or 0)
OUT_CHANNEL = os.getenv("TELEGRAM_CHANNEL_ID", "").strip()
FOOTBALL_API_KEY = os.getenv("FOOTBALL_API_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
TIMEZONE = os.getenv("TIMEZONE", "Asia/Tehran").strip()
SCAN_INTERVAL = max(15, int(os.getenv("SCAN_INTERVAL_MINUTES", "60")))
DAILY_BUDGET = max(10, int(os.getenv("DAILY_API_BUDGET", "85")))
MIN_CONFIDENCE = float(os.getenv("MIN_SIGNAL_CONFIDENCE", "0.65"))
