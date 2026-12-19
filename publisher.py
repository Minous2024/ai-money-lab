import json
import os
import urllib.parse
import urllib.request
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).parent
QUEUE_FILE = ROOT / "content.json"
STATE_FILE = ROOT / "state.json"
TZ = ZoneInfo("Europe/Helsinki")
SLOTS = {9: "morning", 14: "afternoon", 19: "evening"}
SLOT_ORDER = ("morning", "afternoon", "evening")


def load_json(path, default):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def telegram_send(token, chat_id, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": "true",
    }).encode()
    req = urllib.request.Request(url, data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))
    if not result.get("ok"):
        raise RuntimeError(f"Telegram API error: {result}")
    return result["result"]["message_id"]


def choose_post(queue, slot, day_number):
    candidates = [p for p in queue if p.get("slot") == slot and p.get("text")]
    if not candidates:
        return None
    return candidates[day_number % len(candidates)]


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHANNEL", "@AI_Mone_Lab").strip()
    dry_run = os.environ.get("DRY_RUN", "true").lower() == "true"
    manual_publish = os.environ.get("MANUAL_PUBLISH", "false").lower() == "true"

    if not token and not dry_run:
        raise SystemExit("Missing TELEGRAM_BOT_TOKEN secret.")

    now = datetime.now(TZ)
    queue = load_json(QUEUE_FILE, [])
    state = load_json(STATE_FILE, {"posted": []})
    state.setdefault("posted", [])
    day_key = now.strftime("%Y-%m-%d")
    day_number = now.date().toordinal()

    if manual_publish:
        slot = next(
            (candidate for candidate in SLOT_ORDER
             if f"{day_key}:{candidate}" not in state["posted"]),
            None,
        )
        if slot is None:
            print("All three slots have already been published today.")
            return
        print(f"Manual publish requested; sending the next slot: {slot}.")
    else:
        slot = SLOTS.get(now.hour)
        if slot is None:
            print(f"No scheduled post at {now:%H:%M} Helsinki time.")
            return

    post_key = f"{day_key}:{slot}"
    if post_key in state["posted"]:
        print(f"Already published: {post_key}")
        return

    post = choose_post(queue, slot, day_number)
    if not post:
        raise SystemExit(f"No content configured for slot: {slot}")

    message = post["text"]
    if dry_run:
        print(f"[DRY RUN] Would publish {post_key} to {chat_id}:\n{message}")
        return

    message_id = telegram_send(token, chat_id, message)
    state["posted"].append(post_key)
    state["posted"] = state["posted"][-90:]
    STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Published {post_key}; Telegram message_id={message_id}")


if __name__ == "__main__":
    main()
