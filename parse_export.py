"""
Parses JSON exports from DiscordChatExporter and loads them into the local DB.
Usage: python parse_export.py export1.json export2.json ...
"""

import json
import re
import sys
from datetime import datetime, timezone
from db import init_db, save_message


def parse_timestamp(ts: str) -> datetime:
    ts = ts.replace("Z", "+00:00")
    ts = re.sub(r'(\.\d+)([+-])', lambda m: m.group(1).ljust(7, '0') + m.group(2), ts)
    return datetime.fromisoformat(ts).astimezone(timezone.utc)


def load_export(path: str) -> int:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    channel_name = data["channel"]["name"]
    messages = data.get("messages", [])
    count = 0

    for msg in messages:
        content = msg.get("content", "").strip()
        if not content:
            continue
        if msg.get("author", {}).get("isBot", False):
            continue

        save_message(
            message_id=msg["id"],
            channel_name=channel_name,
            author=msg["author"].get("displayName") or msg["author"]["name"],
            content=content,
            timestamp=parse_timestamp(msg["timestamp"]),
        )
        count += 1

    return count


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python parse_export.py <export.json> [export2.json ...]")
        sys.exit(1)

    init_db()
    total = 0
    for path in sys.argv[1:]:
        n = load_export(path)
        print(f"{path}: loaded {n} messages")
        total += n
    print(f"\nTotal: {total} messages imported. Run 'python summarizer.py' to generate summary.")
