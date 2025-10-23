# core/prices.py
import requests
from .config import COINGECKO_API


def get_price(coin_name: str):
    """
    Fetch real-time price data from CoinGecko.
    Handles both name and symbol lookup (e.g. 'aster' or 'astr').
    """
    # 1️⃣ Try to find the correct CoinGecko ID
    search_url = f"{COINGECKO_API}/search?query={coin_name}"
    response = requests.get(search_url)
    data = response.json()

    if not data.get("coins"):
        return None, f"❌ No results found for '{coin_name}'"

    # Get first matching result
    coin_id = data["coins"][0]["id"]

    # 2️⃣ Fetch current price
    price_url = f"{COINGECKO_API}/simple/price?ids={coin_id}&vs_currencies=usd"
    price_response = requests.get(price_url)
    price_data = price_response.json()

    price = price_data.get(coin_id, {}).get("usd", None)
    if price is None:
        return None, f"⚠️ Couldn't fetch price for {coin_id}"

    # 3️⃣ Format nicely
    return price, f"{coin_id.upper()} → ${price:,.6f}"
