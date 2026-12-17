import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(__file__)
CONFIG = os.path.join(ROOT, "content.json")
TZ = ZoneInfo("Asia/Krasnoyarsk")

def telegram(method, payload):
    token = os.environ["ADK_TELEGRAM_BOT_TOKEN"]
    url = f"https://api.telegram.org/bot{token}/{method}"
    data = urllib.parse.urlencode(payload).encode()
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode())
    if not result.get("ok"):
        raise RuntimeError(f"Telegram API error: {result}")
    return result

def select_post(posts, now):
    # Three daily slots in Krasnoyarsk time: 09:00, 14:00, 19:00.
    if now.hour < 12:
        slot = 0
    elif now.hour < 17:
        slot = 1
    else:
        slot = 2
    index = (now.timetuple().tm_yday * 3 + slot) % len(posts)
    return posts[index]

def main():
    with open(CONFIG, encoding="utf-8") as f:
        config = json.load(f)
    posts = config["posts"]
    now = datetime.now(TZ)
    post = select_post(posts, now)
    channel = os.environ.get("ADK_TELEGRAM_CHANNEL", "").strip()
    if not channel:
        raise RuntimeError("ADK_TELEGRAM_CHANNEL is not configured")
    dry_run = "--dry-run" in sys.argv or os.environ.get("DRY_RUN", "false").lower() == "true"
    print(f"Local time: {now.isoformat()} | post type: {post['type']}")
    if dry_run:
        print("DRY RUN — message was not sent.")
        print(post["text"])
        return
    telegram("sendMessage", {
        "chat_id": channel,
        "text": post["text"],
        "parse_mode": "HTML",
        "disable_web_page_preview": "true"
    })
    print("Published successfully.")

if __name__ == "__main__":
    main()
