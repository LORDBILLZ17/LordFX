import json
import os

PORTFOLIO_FILE = "portfolio.json"

def load_portfolio():
    if not os.path.exists(PORTFOLIO_FILE):
        return {}
    with open(PORTFOLIO_FILE, "r") as f:
        return json.load(f)

def save_portfolio(portfolio):
    with open(PORTFOLIO_FILE, "w") as f:
        json.dump(portfolio, f, indent=4)

def add_coin(coin, amount):
    portfolio = load_portfolio()
    portfolio[coin] = portfolio.get(coin, 0) + amount
    save_portfolio(portfolio)
    print(f"✅ Added {amount} {coin.upper()} to portfolio.")

def show_portfolio(return_as_dict=False):
    portfolio = load_portfolio()
    if return_as_dict:
        return portfolio
    if not portfolio:
        return "📭 Portfolio is empty."
    return "\n".join([f"{c.upper()}: {a}" for c, a in portfolio.items()])

def remove_coin(coin):
    portfolio = load_portfolio()
    if coin in portfolio:
        del portfolio[coin]
        save_portfolio(portfolio)
        print(f"🗑️ Removed {coin.upper()} from portfolio.")
    else:
        print("⚠️ Coin not found in portfolio.")
