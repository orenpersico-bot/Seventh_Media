import feedparser
import requests
import json
import time
import os
from datetime import datetime

# ─── הגדרות ───────────────────────────────────────────
BOT_TOKEN   = "8643218365:AAFIUwDzuWQjVa2WA8CkwpLD5dlJLiZTdy4"
CHANNEL_ID  = "@Seventh_Media"
RSS_URL     = "https://www.the7eye.org.il/feed"
CHECK_EVERY = 300
SEEN_FILE   = "seen_entries.json"
# ──────────────────────────────────────────────────────


def load_seen():
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r") as f:
            return set(json.load(f))
    return set()


def save_seen(seen):
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)


def send_message(text):
    url = "https://api.telegram.org/bot" + BOT_TOKEN + "/sendMessage"
    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }
    resp = requests.post(url, json=payload, timeout=10)
    resp.raise_for_status()


def format_entry(entry):
    title   = getattr(entry, "title", "ללא כותרת")
    link    = getattr(entry, "link", "")
    summary = getattr(entry, "summary", "")

    if len(summary) > 300:
        summary = summary[:297] + "..."

    msg = "<b>" + title + "</b>\n\n"
    if summary:
        msg += summary + "\n\n"
    if link:
        msg += "<a href='" + link + "'>🔗 קרא עוד</a>"

    return msg


def check_feed(seen):
    print("[" + datetime.now().strftime("%H:%M:%S") + "] בודק פיד...")
    feed = feedparser.parse(RSS_URL)

    if feed.bozo:
        print("שגיאה בפיד: " + str(feed.bozo_exception))
        return seen

    new_items = 0
    for entry in reversed(feed.entries):
        entry_id = getattr(entry, "id", entry.get("link", entry.get("title", "")))

        if entry_id in seen:
            continue

        try:
            msg = format_entry(entry)
            send_message(msg)
            seen.add(entry_id)
            save_seen(seen)
            new_items += 1
            print("פורסם: " + getattr(entry, "title", entry_id))
            time.sleep(2)
        except Exception as e:
            print("שגיאה בשליחה: " + str(e))

    if new_items == 0:
        print("   אין פריטים חדשים.")

    return seen


def main():
    print("בוט RSS to Telegram מופעל!")
    print("פיד: " + RSS_URL)
    print("ערוץ: " + CHANNEL_ID)
    print("בדיקה כל " + str(CHECK_EVERY // 60) + " דקות\n")

    seen = load_seen()

    if not seen:
        print("הרצה ראשונה - סורק פיד קיים ללא פרסום...")
        feed = feedparser.parse(RSS_URL)
        for entry in feed.entries:
            entry_id = getattr(entry, "id", entry.get("link", entry.get("title", "")))
            seen.add(entry_id)
        save_seen(seen)
        print("סומנו " + str(len(seen)) + " פריטים קיימים. מעכשיו יפורסמו רק פריטים חדשים.\n")

    while True:
        seen = check_feed(seen)
        time.sleep(CHECK_EVERY)


if __name__ == "__main__":
    main()