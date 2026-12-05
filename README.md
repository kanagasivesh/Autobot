# 🤖 Autobot — Cloud Automation Bot

> Runs entirely on **GitHub Actions** · Zero infrastructure cost · No server needed

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat&logo=github-actions&logoColor=white)](https://github.com/features/actions)
[![Telegram](https://img.shields.io/badge/Telegram-26A5E4?style=flat&logo=telegram&logoColor=white)](https://telegram.org)
[![Supabase](https://img.shields.io/badge/Supabase-3ECF8E?style=flat&logo=supabase&logoColor=white)](https://supabase.com)

---

## 💡 What It Does

A personal automation bot that handles repetitive tasks on a schedule —
completely free, running in the cloud 24/7 via GitHub Actions.

---

## ⚙️ Automated Workflows

| Workflow | What It Does | Schedule |
|---|---|---|
| `leetcode-daily.yml` | Sends today's LeetCode challenge to Telegram | Daily 9:30 AM IST |
| `epic-games.yml` | Fetches free Epic Games + sends claim link | Every 5 days |
| `supabase-keepalive.yml` | Pings Supabase to prevent DB hibernation | Every 5 days |

---

## 🏗️ Architecture

```
Autobot/
├── .github/
│   └── workflows/
│       ├── leetcode-daily.yml    # LeetCode cron job
│       ├── epic-games.yml        # Epic Games scraper
│       └── supabase-keepalive.yml # DB ping
├── bot.py                         # Telegram interactive bot (Render)
├── requirements.txt
└── README.md
```

**Two modes:**
- **Scheduled** — GitHub Actions cron jobs (free, always-on)
- **Interactive** — Telegram bot hosted on Render (command-based)

---

## 🤖 Telegram Commands

| Command | Action |
|---|---|
| `/leetcode` | Today's LeetCode challenge |
| `/epic` | Free Epic Games + claim link |
| `/supabase` | Ping Supabase DB endpoints |
| `/all` | Run all commands at once |
| `/help` | Show command list |

---

## 🚀 Setup

### 1. Fork this repo

### 2. Add GitHub Secrets
Go to Repo → Settings → Secrets → Actions:

```
TELEGRAM_BOT_TOKEN    # From @BotFather
TELEGRAM_CHAT_ID      # Your chat ID
SUPABASE_URL_1        # Supabase project URL
SUPABASE_ANON_KEY_1   # Supabase anon key
```

### 3. Enable Actions
Go to Actions tab → Enable workflows → They run automatically on schedule.

### 4. (Optional) Deploy interactive bot to Render
```bash
pip install -r requirements.txt
python bot.py
```

---

## 🌟 Why This Approach?

-      **Zero cost** — GitHub Actions free tier is more than enough
-      **Zero maintenance** — no server to manage
-      **Extensible** — add any new workflow in minutes
-      **Reliable** — GitHub's infrastructure handles uptime

---

## 📄 License

MIT © [Kanagasivesh](https://github.com/kanagasivesh)
