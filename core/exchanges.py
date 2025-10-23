# core/exchanges.py
import requests
from .config import COINGECKO_API


def list_top_exchanges(limit=10):
    """Fetch top exchanges and return as formatted string"""
    try:
        url = f"{COINGECKO_API}/exchanges"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()[:limit]

        result = "🏦 *Top Crypto Exchanges (by trust score)*\n\n"
        for idx, ex in enumerate(data, start=1):
            result += f"{idx}. {ex['name']} — Trust: {ex['trust_score']} — Vol: ${ex['trade_volume_24h_btc']:,.2f} BTC\n"
        return result
    except Exception as e:
        return f"⚠️ Error fetching exchanges: {e}"


def get_exchange_details(exchange_id):
    """Fetch specific exchange details and return formatted info"""
    try:
        url = f"{COINGECKO_API}/exchanges/{exchange_id.lower()}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        ex = response.json()

        details = (
            f"🏦 *{ex['name']}*\n"
            f"🌍 Country: {ex.get('country', 'N/A')}\n"
            f"📅 Year Established: {ex.get('year_established', 'N/A')}\n"
            f"🔗 URL: {ex.get('url', 'N/A')}\n"
            f"📊 Trust Score: {ex.get('trust_score', 'N/A')}\n"
            f"💰 24h Volume (BTC): {ex.get('trade_volume_24h_btc', 0):,.2f}\n"
        )
        return details
    except Exception as e:
        return f"⚠️ Exchange not found or error: {e}"
