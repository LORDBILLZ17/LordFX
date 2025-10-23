import os
from dotenv import load_dotenv

COINGECKO_API = "https://api.coingecko.com/api/v3"

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")