import asyncio
import logging
import os
from typing import Any

import psycopg2
import requests
from telegram import BotCommand, Update
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=os.getenv("LOG_LEVEL", "INFO"),
)
# HTTP client URLs include the Telegram bot token; never log them.
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logger = logging.getLogger("nooteefybot")

BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_PATH = os.getenv("WEBHOOK_PATH", "telegram-webhook")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
PORT = int(os.getenv("PORT", "10000"))
TIMEOUT = 20
SUPABASE_DASHBOARD_URL = "https://supabase.com/dashboard/org/tdxqtxnlrfnafqdyugjq"

SUPABASE_DATABASES = [
    ("Project 1", os.getenv("SUPABASE_DB_URL_1", "")),
    ("Project 2", os.getenv("SUPABASE_DB_URL_2", "")),
]

LEETCODE_QUERY = """
query questionOfToday {
  activeDailyCodingChallengeQuestion {
    date
    link
    question { title difficulty }
  }
}
"""

def http_get(url: str, **kwargs: Any) -> requests.Response:
    return requests.get(url, timeout=TIMEOUT, **kwargs)

def http_post(url: str, **kwargs: Any) -> requests.Response:
    return requests.post(url, timeout=TIMEOUT, **kwargs)

async def fetch_leetcode() -> str:
    response = await asyncio.to_thread(
        http_post,
        "https://leetcode.com/graphql",
        json={"query": LEETCODE_QUERY},
        headers={"Content-Type": "application/json", "User-Agent": "nooteefybot/1.0"},
    )
    response.raise_for_status()
    payload = response.json()
    challenge = payload.get("data", {}).get("activeDailyCodingChallengeQuestion")
    if not challenge:
        raise RuntimeError("LeetCode did not return today's challenge.")
    question = challenge["question"]
    return (
        f"📚 LeetCode Daily Challenge\n\n"
        f"{question['title']} — {question['difficulty']}\n"
        f"👉 https://leetcode.com{challenge['link']}"
    )

async def fetch_epic_games() -> str:
    url = (
        "https://store-site-backend-static.ak.epicgames.com/freeGamesPromotions"
        "?locale=en-US&country=IN&allowCountries=IN"
    )
    response = await asyncio.to_thread(http_get, url)
    response.raise_for_status()
    payload = response.json()
    elements = payload.get("data", {}).get("Catalog", {}).get("searchStore", {}).get("elements", [])
    games = []
    for item in elements:
        promotions = item.get("promotions") or {}
        for offer_group in promotions.get("promotionalOffers") or []:
            for offer in offer_group.get("promotionalOffers") or []:
                if offer.get("discountSetting", {}).get("discountPercentage") == 0:
                    title = item.get("title", "Untitled game")
                    if title not in games:
                        games.append(title)
    if not games:
        return "🎮 No free Epic Games offer is listed right now.\n👉 https://store.epicgames.com/en-US/free-games"
    listing = "\n".join(f"• {name}" for name in games)
    return f"🎮 Epic Games — Free Games\n\n{listing}\n\n👉 Claim: https://store.epicgames.com/en-US/free-games"

def check_supabase_database(db_url: str) -> bool:
    if not db_url:
        return False
    connection = None
    try:
        connection = psycopg2.connect(db_url, connect_timeout=15)
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
            return cursor.fetchone() == (1,)
    except Exception as exc:
        # Do not log connection strings or exception messages (they may contain host/user details).
        logger.warning("Supabase database ping failed (%s)", type(exc).__name__)
        return False
    finally:
        if connection is not None:
            connection.close()

async def ping_supabase() -> str:
    checks = await asyncio.gather(*[
        asyncio.to_thread(check_supabase_database, db_url)
        for _, db_url in SUPABASE_DATABASES
    ])
    results = [
        f"{'✅' if ok else '❌'} {name}: {'HE IS ALIVE' if ok else 'GAME OVER'}"
        for (name, _), ok in zip(SUPABASE_DATABASES, checks)
    ]
    if all(checks):
        return "HE IS ALIVE 🟢\n" + "\n".join(results)
    return (
        "GAME OVER 🔴\n"
        + "\n".join(results)
        + f'\n<a href="{SUPABASE_DASHBOARD_URL}">OPEN SUPABASE DASHBOARD</a>'
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "👋 Nooteefy is online!\n\n"
        "/leetcode — Today's LeetCode challenge\n"
        "/epic — Current Epic free games\n"
        "/supabase — Check both Supabase databases\n"
        "/all — Run all three checks together\n"
        "/help — Show commands"
    )

async def leetcode(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = await update.effective_message.reply_text("Fetching today's LeetCode challenge…")
    try:
        await message.edit_text(await fetch_leetcode(), disable_web_page_preview=True)
    except Exception:
        logger.exception("LeetCode command failed")
        await message.edit_text("⚠️ Could not fetch today's challenge. Please try again shortly.")

async def epic(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = await update.effective_message.reply_text("Checking Epic Games offers…")
    try:
        await message.edit_text(await fetch_epic_games(), disable_web_page_preview=True)
    except Exception:
        logger.exception("Epic command failed")
        await message.edit_text("⚠️ Could not fetch Epic Games offers. Please try again shortly.")

async def supabase(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = await update.effective_message.reply_text("Checking both Supabase databases…")
    try:
        await message.edit_text(
            await ping_supabase(),
            parse_mode="HTML",
            disable_web_page_preview=True,
        )
    except Exception:
        logger.exception("Supabase command failed")
        await message.edit_text(
            f'GAME OVER 🔴\n<a href="{SUPABASE_DASHBOARD_URL}">OPEN SUPABASE DASHBOARD</a>',
            parse_mode="HTML",
            disable_web_page_preview=True,
        )

async def all_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = await update.effective_message.reply_text("🔄 Running all three checks…")

    async def safe_check(name: str, check, failure_text: str) -> str:
        try:
            return await check
        except Exception:
            logger.exception("%s check failed in /all", name)
            return failure_text

    leetcode_result, epic_result, supabase_result = await asyncio.gather(
        safe_check("LeetCode", fetch_leetcode(), "📚 LeetCode: ⚠️ Could not fetch today's challenge."),
        safe_check("Epic Games", fetch_epic_games(), "🎮 Epic Games: ⚠️ Could not fetch free-game offers."),
        safe_check("Supabase", ping_supabase(), "🗄️ GAME OVER 🔴"),
    )

    report = (
        "📊 Nooteefy — Complete Report\n\n"
        f"{leetcode_result}\n\n"
        f"{epic_result}\n\n"
        f"{supabase_result}"
    )
    await message.edit_text(report, parse_mode="HTML", disable_web_page_preview=True)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "🤖 Nooteefy commands\n\n"
        "/start — Start Nooteefy\n"
        "/leetcode — Today's LeetCode challenge\n"
        "/epic — Current Epic free games + claim link\n"
        "/supabase — Check both Supabase databases\n"
        "/all — Run LeetCode, Epic Games and Supabase checks\n"
        "/help — Show this help"
    )

async def post_init(application: Application) -> None:
    await application.bot.set_my_commands([
        BotCommand("start", "Start Nooteefy"),
        BotCommand("leetcode", "Get today's LeetCode challenge"),
        BotCommand("epic", "Check Epic Games free games"),
        BotCommand("supabase", "Check both Supabase databases"),
        BotCommand("all", "Run all three checks together"),
        BotCommand("help", "Show all commands"),
    ])

def main() -> None:
    public_url = os.getenv("RENDER_EXTERNAL_URL", "").rstrip("/")
    if not public_url:
        raise RuntimeError("RENDER_EXTERNAL_URL is missing; deploy this app as a Render Web Service.")
    if not WEBHOOK_PATH or "/" in WEBHOOK_PATH:
        raise RuntimeError("WEBHOOK_PATH must be a single URL path segment.")

    application = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .connect_timeout(30)
        .read_timeout(60)
        .write_timeout(30)
        .pool_timeout(30)
        .post_init(post_init)
        .build()
    )
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("leetcode", leetcode))
    application.add_handler(CommandHandler("epic", epic))
    application.add_handler(CommandHandler("supabase", supabase))
    application.add_handler(CommandHandler("all", all_command))
    application.add_handler(CommandHandler("help", help_command))

    application.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=WEBHOOK_PATH,
        webhook_url=f"{public_url}/{WEBHOOK_PATH}",
        secret_token=WEBHOOK_SECRET or None,
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=False,
    )

if __name__ == "__main__":
    main()
