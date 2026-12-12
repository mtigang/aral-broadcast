#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ارسال سریع اطلاعیه آرال از PyDroid / کامپیوتر
- متن و entities از broadcast_draft.json (خروجی ربات)
- آیدی‌ها از user_ids_15k.json (گیت‌هاب)
- سنجاق دوطرفه
- نمایش زنده پیشرفت
"""

import json
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# ====== تنظیمات ======
BOT_TOKEN = "PUT_BOT_TOKEN_HERE"
DRAFT_FILE = "broadcast_draft.json"          # خروجی ربات
IDS_FILE = "user_ids_15k.json"               # از گیت‌هاب دانلود کنید
# یا مستقیم:
# IDS_URL = "https://raw.githubusercontent.com/mtigang/aral-broadcast/main/user_ids_15k.json"

CONCURRENCY = 20          # همزمانی (سریع)
BASE_DELAY = 0.03         # فاصله نرم بین ارسال‌ها
PRINT_EVERY = 50

API = "https://api.telegram.org/bot" + BOT_TOKEN

lock = threading.Lock()
stats = {"sent": 0, "fail": 0, "pinned": 0, "done": 0, "total": 0}
start_ts = time.time()


def api(method, payload):
    data = json.dumps(payload).encode("utf-8")
    req = Request(
        API + "/" + method,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode("utf-8"))
    except HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        try:
            return json.loads(body)
        except Exception:
            return {"ok": False, "description": body[:250], "error_code": getattr(e, "code", 0)}
    except URLError as e:
        return {"ok": False, "description": str(e)}


def progress():
    with lock:
        d = stats["done"]
        s = stats["sent"]
        f = stats["fail"]
        p = stats["pinned"]
        t = stats["total"]
    elapsed = max(time.time() - start_ts, 0.001)
    rate = d / elapsed
    left = max(t - d, 0)
    eta = left / rate if rate > 0 else 0
    print(
        f"[{d}/{t}] ok={s} fail={f} pin={p} | {rate:.1f}/s | ETA {eta/60:.1f}m",
        flush=True,
    )


def handle_one(uid, text, entities):
    payload = {
        "chat_id": uid,
        "text": text,
        "disable_web_page_preview": True,
    }
    if entities:
        payload["entities"] = entities

    res = api("sendMessage", payload)
    if not res.get("ok"):
        desc = str(res.get("description", ""))
        code = res.get("error_code")
        if code == 429 or "Too Many" in desc:
            retry = 1
            try:
                retry = int(res.get("parameters", {}).get("retry_after", 1))
            except Exception:
                pass
            time.sleep(max(retry, 1))
            res = api("sendMessage", payload)
        if not res.get("ok"):
            with lock:
                stats["fail"] += 1
                stats["done"] += 1
            return False

    with lock:
        stats["sent"] += 1
    mid = res["result"]["message_id"]

    pin = api(
        "pinChatMessage",
        {
            "chat_id": uid,
            "message_id": mid,
            "disable_notification": True,
            "both_sides": True,
        },
    )
    if pin.get("ok"):
        with lock:
            stats["pinned"] += 1

    with lock:
        stats["done"] += 1
        done = stats["done"]
    if done % PRINT_EVERY == 0 or done == stats["total"]:
        progress()
    time.sleep(BASE_DELAY)
    return True


def main():
    draft = json.load(open(DRAFT_FILE, "r", encoding="utf-8"))
    text = draft["text"]
    entities = draft.get("entities") or []

    users = json.load(open(IDS_FILE, "r", encoding="utf-8"))
    users = [int(x) for x in users]
    stats["total"] = len(users)

    print("users:", len(users))
    print("entities:", len(entities))
    print("concurrency:", CONCURRENCY)
    print("--- start ---", flush=True)

    with ThreadPoolExecutor(max_workers=CONCURRENCY) as ex:
        futs = [ex.submit(handle_one, uid, text, entities) for uid in users]
        for _ in as_completed(futs):
            pass

    progress()
    print("DONE", dict(stats), flush=True)


if __name__ == "__main__":
    main()
