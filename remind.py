"""Sends a workout reminder to Telegram on workout days (Mon/Wed/Fri by default).
Runs on GitHub Actions, so your computer can be off."""
import datetime as dt
import os
import random
import sys
from zoneinfo import ZoneInfo

import requests

# ---- Your settings --------------------------------------------------------
TIMEZONE = "America/Toronto"
REMIND_AT_HOUR = 18                 # 18 = 6 PM. GitHub may deliver it 5-15 min late.
WORKOUT_DAYS = [0, 2, 4]            # 0=Mon 1=Tue 2=Wed 3=Thu 4=Fri 5=Sat 6=Sun
PLAN_START = dt.date(2026, 12, 14)  # week 1 of your tracker
PLAN_WEEKS = 4
TRACKER_URL = "https://claude.ai/artifact/GcqkWntF435NYDDPct9wVs"

ROUTINE = [  # from the "Routine" tab of your tracker
    ("Push-ups", "3 x as many as you can (good form)"),
    ("Squats", "3 x 15-25"),
    ("Rows (under a table)", "3 x 8-15"),
    ("Lunges", "3 x 10-15 each leg"),
    ("Chair dips", "3 x 10-15"),
    ("Glute bridges", "3 x 15-20"),
    ("Plank", "3 x 30-60 sec"),
]

PEP_TALKS = [
    "You never regret a workout you actually did.",
    "30 minutes. That's it. Go.",
    "Future you is watching. Don't let them down.",
    "Motivation gets you started, habit keeps you going.",
    "Beat last time. Even by one rep.",
    "The hardest part is the first push-up. Do it now.",
    "No gym, no excuses: your floor is right there.",
    "Small wins stack up. Get today's.",
]
# ---------------------------------------------------------------------------


def build_message(today: dt.date) -> str:
    days_in = (today - PLAN_START).days
    week = days_in // 7 + 1
    if days_in < 0:
        header = f"Your plan starts {PLAN_START:%a %b %d}. Warm-up round today?"
    elif week <= PLAN_WEEKS:
        header = f"Week {week} of {PLAN_WEEKS}"
    else:
        header = "Plan finished. Keep the streak alive!"
    lines = [f"💪 <b>Time to work out!</b>  ({header})", "", f"<i>{random.choice(PEP_TALKS)}</i>", ""]
    lines += [f"• {name}: {sets}" for name, sets in ROUTINE]
    lines += ["", "Rest 1-2 min between sets. 20+ clean reps? Move to the harder version.",
              "", f"✅ When you're done, tick it in your tracker:\n{TRACKER_URL}"]
    return "\n".join(lines)


def main():
    now = dt.datetime.now(ZoneInfo(TIMEZONE))
    force = "--now" in sys.argv
    if not force:
        if now.weekday() not in WORKOUT_DAYS:
            print(f"{now:%a %H:%M}: not a workout day, nothing sent.")
            return
        if now.hour != REMIND_AT_HOUR:
            # GitHub runs this twice (to handle daylight saving); only the right hour sends.
            print(f"{now:%a %H:%M}: not {REMIND_AT_HOUR}:00 here, nothing sent.")
            return
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        sys.exit("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID secret (see README).")
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=20,
                          json={"chat_id": chat, "text": build_message(now.date()),
                                "parse_mode": "HTML", "disable_web_page_preview": True}).json()
    except Exception as e:  # never print the URL: it contains the token
        sys.exit(f"Couldn't reach Telegram ({type(e).__name__}).")
    if not r.get("ok"):
        sys.exit(f"Telegram said: {r.get('description')}")
    print("Reminder sent!")


if __name__ == "__main__":
    main()
