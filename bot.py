import asyncio
import logging
import os
from typing import Any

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

SUPABASE_PROJECTS = [
    ("Project 1", os.getenv("SUPABASE_URL_1", ""), os.getenv("SUPABASE_ANON_KEY_1", "")),
    ("Project 2", os.getenv("SUPABASE_URL_2", ""), os.getenv("SUPABASE_ANON_KEY_2", "")),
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

async def ping_supabase() -> str:
    results = []
    for name, base_url, api_key in SUPABASE_PROJECTS:
        if not base_url or not api_key:
            results.append(f"⚠️ {name}: missing URL or publishable key in Render environment.")
            continue
        url = base_url.rstrip("/") + "/auth/v1/health"
        try:
            response = await asyncio.to_thread(
                http_get,
                url,
                headers={
                    "apikey": api_key,
                    "Authorization": f"Bearer {api_key}",
                    "Accept": "application/json",
                },
            )
            if response.status_code < 500:
                results.append(f"✅ {name}: reachable (HTTP {response.status_code})")
            else:
                results.append(f"❌ {name}: server error (HTTP {response.status_code})")
        except requests.RequestException as exc:
            logger.warning("%s ping failed: %s", name, type(exc).__name__)
            results.append(f"❌ {name}: request failed ({type(exc).__name__})")
    return "🗄️ Supabase Keep-Alive Check\n\n" + "\n".join(results)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "👋 Nooteefy is online!\n\n"
        "/leetcode — Today's LeetCode challenge\n"
        "/epic — Current Epic free games\n"
        "/supabase — Ping both Supabase projects\n"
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
    message = await update.effective_message.reply_text("Pinging both Supabase projects…")
    try:
        await message.edit_text(await ping_supabase())
    except Exception:
        logger.exception("Supabase command failed")
        await message.edit_text("⚠️ Supabase check could not be completed.")

async def all_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = await update.effective_message.reply_text("🔄 Running all three checks…")

    async def safe_check(name: str, check, failure_text: str) -> str:
        try:
            return await check
        except Exception as exc:
            logger.exception("%s check failed in /all", name)
            return failure_text

    leetcode_result, epic_result, supabase_result = await asyncio.gather(
        safe_check("LeetCode", fetch_leetcode(), "📚 LeetCode: ⚠️ Could not fetch today's challenge."),
        safe_check("Epic Games", fetch_epic_games(), "🎮 Epic Games: ⚠️ Could not fetch free-game offers."),
        safe_check("Supabase", ping_supabase(), "🗄️ Supabase: ⚠️ Checks could not be completed."),
    )

    report = (
        "📊 Nooteefy — Complete Report\n\n"
        f"{leetcode_result}\n\n"
        f"{epic_result}\n\n"
        f"{supabase_result}"
    )
    await message.edit_text(report, disable_web_page_preview=True)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "🤖 Nooteefy commands\n\n"
        "/start — Start the bot\n"
        "/leetcode — Today's LeetCode challenge\n"
        "/epic — Current Epic free games + claim link\n"
        "/supabase — Ping both configured Supabase projects\n"
        "/all — Run LeetCode, Epic Games and Supabase checks\n"
        "/help — Show this help"
    )

async def post_init(application: Application) -> None:
    await application.bot.set_my_commands([
        BotCommand("start", "Start Nooteefy"),
        BotCommand("leetcode", "Get today's LeetCode challenge"),
        BotCommand("epic", "Check Epic Games free games"),
        BotCommand("supabase", "Ping both Supabase projects"),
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
