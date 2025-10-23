# core/alerts.py
import time
from core.prices import get_price


def price_alert(coin_name: str, target_price: float):
    """
    Continuously checks coin price and alerts when target is reached.
    """
    print(f"🚀 Tracking {coin_name.upper()}... (target ${target_price})")

    while True:
        price, _ = get_price(coin_name)  # unpack tuple: (price, message)

        if price is None:
            print("⚠️ Unable to fetch price. Retrying in 30s...")
            time.sleep(30)
            continue

        print(f"💰 {coin_name.upper()} current: ${price:,.6f}")

        if price >= target_price:
            print(f"🎯 ALERT! {coin_name.upper()} hit ${price:,.6f}")
            break

        time.sleep(30)  # check every 30 seconds
