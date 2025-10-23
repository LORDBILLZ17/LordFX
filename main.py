from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters
)
from core.config import TELEGRAM_TOKEN
from core.prices import get_price
from core.alerts import price_alert
from core.portfolio import add_coin, show_portfolio, remove_coin
from core.exchanges import list_top_exchanges, get_exchange_details
from core.news import get_latest_news
import asyncio

# Store user states and portfolio data per user
user_states = {}
sleeping_users = set()
user_portfolios = {}  # { user_id: { 'bitcoin': 0.5, 'eth': 2.0 } }

# --- /start command ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = update.effective_user.first_name or "Trader"

    # Wake user if previously sleeping
    if user_id in sleeping_users:
        sleeping_users.remove(user_id)

    menu = (
        f"👋 Hello {user}!\n"
        "💠 Welcome to *LordFX — Your AI Crypto Assistant.*\n\n"
        "Choose an option:\n"
        "1️⃣ Track live coin price\n"
        "2️⃣ Set price alert\n"
        "3️⃣ Open Portfolio Manager\n"
        "4️⃣ View Top Exchanges\n"
        "5️⃣ Latest Crypto News\n"
        "6️⃣ Exit\n"
        "7️⃣ Connect Wallet"
    )
    user_states[user_id] = None
    await update.message.reply_text(menu, parse_mode="Markdown")


# --- /back command ---
async def back(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Return user to the main menu"""
    user_id = update.effective_user.id
    user_states[user_id] = None
    await start(update, context)


# --- Handle all text messages ---
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip().lower()

    # --- Sleep check ---
    if user_id in sleeping_users:
        await update.message.reply_text("💤 I'm asleep. Type /start to wake me up.")
        return

    # ====== Connect Wallet ======
    if user_states.get(user_id) == "await_wallet":
        wallet = text.strip()
        if len(wallet) < 10:
            await update.message.reply_text("⚠️ Invalid address. Try again.")
            return
        portfolio = user_portfolios.setdefault(user_id, {})
        portfolio["wallet_address"] = wallet
        user_states[user_id] = None
        await update.message.reply_text(
            f"✅ Wallet connected!\nAddress: `{wallet}`",
            parse_mode="Markdown"
        )
        await start(update, context)
        return

    # ====== Portfolio Menu ======
    if user_states.get(user_id) == "portfolio_menu":
        if text == "1":
            user_states[user_id] = "add_coin_name"
            await update.message.reply_text("💰 Enter coin name to add (e.g., bitcoin):")
            return
        elif text == "2":
            await send_portfolio(update, user_id)
            await portfolio_menu(update)
            return
        elif text == "3":
            user_states[user_id] = "remove_coin"
            await update.message.reply_text("❌ Enter coin name to remove:")
            return
        elif text == "4":
            user_states[user_id] = None
            await start(update, context)
            return
        else:
            await update.message.reply_text("⚠️ Invalid option. Try again.")
            return

    # --- Add coin flow ---
    elif user_states.get(user_id) == "add_coin_name":
        user_states[user_id] = ("adding", text)
        await update.message.reply_text("Enter amount owned:")
        return

    elif isinstance(user_states.get(user_id), tuple) and user_states[user_id][0] == "adding":
        coin = user_states[user_id][1]
        try:
            amount = float(text)
            portfolio = user_portfolios.setdefault(user_id, {})
            portfolio[coin] = portfolio.get(coin, 0) + amount
            add_coin(coin, amount)
            await update.message.reply_text(f"✅ Added {amount} {coin.upper()} to your portfolio.")
        except ValueError:
            await update.message.reply_text("⚠️ Invalid number. Try again.")
        user_states[user_id] = "portfolio_menu"
        await portfolio_menu(update)
        return

    # --- Remove coin ---
    elif user_states.get(user_id) == "remove_coin":
        coin = text
        portfolio = user_portfolios.get(user_id, {})
        if coin in portfolio:
            del portfolio[coin]
            remove_coin(coin)
            await update.message.reply_text(f"🗑️ Removed {coin.upper()} from your portfolio.")
        else:
            await update.message.reply_text(f"⚠️ {coin.upper()} not found in your portfolio.")
        user_states[user_id] = "portfolio_menu"
        await portfolio_menu(update)
        return

    # ====== Price Alert ======
    if user_states.get(user_id) == "await_alert":
        parts = text.split()
        if len(parts) != 2:
            await update.message.reply_text("⚠️ Format: <coin> <target_price>")
        else:
            coin = parts[0]
            try:
                target = float(parts[1])
                price, _ = get_price(coin)
                if price is None:
                    await update.message.reply_text("⚠️ Coin not found.")
                else:
                    price_alert(coin, target)
                    await update.message.reply_text(
                        f"🚀 Tracking {coin.upper()} (target ${target})\n💰 Current: ${price:,.6f}"
                    )
            except ValueError:
                await update.message.reply_text("⚠️ Invalid target price.")
        user_states[user_id] = None
        return await start(update, context)

    # ====== Exchanges Flow ======
    elif user_states.get(user_id) == "await_exchange_option":
        if text == "1":
            result = list_top_exchanges()
            await update.message.reply_text(f"🌐 *Top Exchanges:*\n\n{result}", parse_mode="Markdown")
            user_states[user_id] = None
            await start(update, context)
        elif text == "2":
            user_states[user_id] = "await_exchange_details"
            await update.message.reply_text("📌 Enter exchange ID (e.g. binance, kucoin):")
        else:
            await update.message.reply_text("⚠️ Invalid option.")
        return

    elif user_states.get(user_id) == "await_exchange_details":
        result = get_exchange_details(text)
        await update.message.reply_text(result, parse_mode="Markdown")
        user_states[user_id] = None
        await start(update, context)
        return

    # ====== Main Menu ======
    if text == "1":
        user_states[user_id] = "await_coin"
        await update.message.reply_text("🔍 Enter coin name:")
        return
    elif text == "2":
        user_states[user_id] = "await_alert"
        await update.message.reply_text("📌 Enter coin and target price (e.g. bitcoin 30000):")
        return
    elif text == "3":
        user_states[user_id] = "portfolio_menu"
        await portfolio_menu(update)
        return
    elif text == "4":
        exchanges_menu = (
            "🌐 Choose an option:\n"
            "1️⃣ Show top exchanges\n"
            "2️⃣ Get details of an exchange"
        )
        user_states[user_id] = "await_exchange_option"
        await update.message.reply_text(exchanges_menu)
        return
    elif text == "5":
        headlines = get_latest_news(limit=5)
        if isinstance(headlines, list) and headlines:
            await update.message.reply_text(
                "📰 <b>Latest Crypto News:</b>\n\n" + "\n\n".join(headlines),
                parse_mode="HTML"
            )
        else:
            await update.message.reply_text("⚠️ No news available right now.")
        await start(update, context)
        return
    elif text == "6":
        sleeping_users.add(user_id)
        await update.message.reply_text("😴 Bot is now sleeping. Type /start to wake me up!")
        return
    elif text == "7":
        user_states[user_id] = "await_wallet"
        await update.message.reply_text("🔗 Please paste your wallet address (ETH, BSC, or BTC):")
        return

    # ====== Direct Coin Lookup ======
    coin = text.lower()
    price, _ = get_price(coin)
    if price is not None:
        await update.message.reply_text(f"💰 {coin.upper()} → ${price:,.6f}")
    else:
        await update.message.reply_text("⚠️ Coin not found. Type /start to see options.")


# --- Portfolio menu ---
async def portfolio_menu(update: Update):
    menu = (
        "💎 *LordFX Portfolio Manager*\n\n"
        "1️⃣ Add coin\n"
        "2️⃣ View portfolio\n"
        "3️⃣ Remove coin\n"
        "4️⃣ Back to main menu"
    )
    await update.message.reply_text(menu, parse_mode="Markdown")


# --- Send formatted portfolio with prices ---
async def send_portfolio(update: Update, user_id: int):
    portfolio = user_portfolios.get(user_id, {})
    if not portfolio:
        await update.message.reply_text("📭 Your portfolio is empty.")
        return

    total_value = 0.0
    message = "📊 *Your Portfolio (Live Value)*\n\n"
    message += "Coin | Amount | Price (USD) | Value (USD)\n"
    message += "----------------------------------------\n"

    for coin, amount in portfolio.items():
        if coin == "wallet_address":
            continue
        price, _ = get_price(coin)
        if price:
            value = amount * price
            total_value += value
            message += f"{coin.upper()} | {amount:.4f} | ${price:,.2f} | ${value:,.2f}\n"
        else:
            message += f"{coin.upper()} | {amount:.4f} | ❌ Price unavailable\n"

    message += "----------------------------------------\n"
    message += f"💰 *Total Portfolio Value:* ${total_value:,.2f}"

    await update.message.reply_text(message, parse_mode="Markdown")


# --- Main bot setup ---
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("back", back))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

    print("🤖 LordFX bot is running...")
    asyncio.run(app.run_polling())


if __name__ == "__main__":
    main()
