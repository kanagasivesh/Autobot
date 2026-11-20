# Autobot
Personal assist
# ☁️ Cloud Automation Bot

Runs entirely in the cloud via **GitHub Actions**. No laptop needed, and **free forever**.

---

## 📁 Workflows

| File | Task | Schedule |
|---|---|---|
| `supabase-keepalive.yml` | Pings Supabase to keep DB active | Every 5 days |
| `epic-games.yml` | Fetches free games + notifies you | Every 5 days |
| `leetcode-daily.yml` | Sends today's challenge to you | Daily at 9:30 AM IST |

---

## 🚀 Usage

1. Go to your repository → **Actions** tab.
2. Select any workflow from the left sidebar.
3. Click the **Run workflow** dropdown and hit the button to trigger a manual run.

---

## ✅ Notifications

**LeetCode (Daily):**
> 📚 **LeetCode Daily Challenge**
> 🟡 Two Sum (Medium)
> 👉 https://leetcode.com/problems/...

**Epic Games (Every 5 days):**
> 🎮 **Epic Games Free Games Alert!**
> Free games available now: Game Title
> 👉 Claim at: https://store.epicgames.com/...

**Supabase (Every 5 days):**
> ✅ **Supabase Keep-Alive:** Ping successful! Your DB is active.

## 🤖 Interactive Telegram commands (Render)

The interactive bot is a separate Render Web Service; it does not replace or modify the three GitHub Actions workflows above.

### Commands
- `/start` -- start the bot
- `/leetcode` -- fetch today's LeetCode challenge
- `/epic` -- fetch currently free Epic Games and the claim link
- `/supabase` -- ping both Supabase REST endpoints
- `/help` -- show the command list
- `/all` -- execute all commands
### Render environment variables
Set these in the Render service's **Environment** page:
- `BOT_TOKEN` -- token from @BotFather (do not commit it)
- `SUPABASE_URL_1`, `SUPABASE_ANON_KEY_1`
- `SUPABASE_URL_2`, `SUPABASE_ANON_KEY_2`
- `WEBHOOK_PATH` -- a private random URL path segment
- `WEBHOOK_SECRET` -- a Telegram webhook secret (letters, numbers, underscore, hyphen; 1–256 chars)

Render provides `RENDER_EXTERNAL_URL` and `PORT` automatically. Build command: `pip install -r requirements.txt`. Start command: `python bot.py`.

The three existing scheduled workflows remain in GitHub Actions and continue to use GitHub repository secrets. Render environment variables are separate and must be configured independently.
