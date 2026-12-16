"""百人一首を Discord に送る（標準ライブラリのみ）。
環境変数: DISCORD_WEBHOOK_URL, SLOT(morning/evening), DRY_RUN(1で送信せず表示のみ)
"""
import csv
import json
import os
import sys
import time
import urllib.request

DIR = os.path.dirname(os.path.abspath(__file__))

slot_env = os.environ.get("SLOT", "morning")

if slot_env not in ("morning", "evening"):
    raise ValueError(f"Invalid SLOT: {slot_env}")

evening = slot_env == "evening"

with open(os.path.join(DIR, "hyakunin.csv"), encoding="utf-8", newline="") as f:
    poems = list(csv.DictReader(f))
assert len(poems) == 100

# 日本時間での「1970年1月1日からの日数」
days = int((time.time() + 9 * 3600) // 86400)
evening = os.environ.get("SLOT") == "evening"
p = poems[(days * 7 + (50 if evening else 0)) % 100]
slot = "🌙 夜" if evening else "☀️ 朝"

content = (
    f"{slot}の百人一首　第{p['番号']}首\n\n"
    f"決まり字：**{p['決まり字']}**\n"
    f"作者：{p['作者']}\n\n"
    f"||{p['上の句']}\n"
    f"{p['下の句']}\n"
    f"意味：{p['意味']}||"
)

if os.environ.get("DRY_RUN") == "1":
    print(content)
    sys.exit(0)

req = urllib.request.Request(
    os.environ["DISCORD_WEBHOOK_URL"],
    data=json.dumps({"content": content, "flags": 4096}).encode("utf-8"),
    headers={"Content-Type": "application/json", "User-Agent": "hyakunin-bot"},
    method="POST",
)
with urllib.request.urlopen(req) as res:
    print("sent", res.status)
