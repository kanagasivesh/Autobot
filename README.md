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
