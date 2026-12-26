#!/usr/bin/env python3
"""Translate the Chinese text fields of the dataset into English (MyMemory free API, cached).

Outputs data/i18n_en.json:
  {"name": {zh: en}, "addr": {...}, "note": {...}, "view_note": {...}, "price_text": {...},
   "tag": {...}, "station": {...}, "mall": {...}, "src_name": {...}}
Manual maps (brands, districts, factory/port labels, view labels) live in tools/i18n_manual.json.
"""
import html
import json
import pathlib
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "raw" / "translate_cache.json"
OUT = ROOT / "data" / "i18n_en.json"
API = "https://api.mymemory.translated.net/get?q={q}&langpair=zh-CN|en&de=sz-coworking-map@example.com"
SKIP = set("0123456789?—-")

# post-fixes for known machine-translation slips (applied on every write; safe to re-run)
SUBS = [
    ("URWORK", "Ucommune"), ("URWork", "Ucommune"), ("UrWork", "Ucommune"),
    ("Tishman Speyer TEC China Resources Building", "TEC China Resources Tower"),
    ("DeTect TEC Kerry Properties Plaza", "TEC Kerry Properties Plaza"),
    ("South Taizhou Innovation Valley OPC Community", "Nantai Yunchuanggu OPC Community"),
    ("Shenzhen Investment Tairan Center", "Shum Yip Tairan Center"),
    ("BEEPLUS Shenzhen New Town", "BEEPLUS Shum Yip Xinchang"),
    ("BEEPLUS Shenzhen Investment Financial Base (Science and Technology Park Financial Base)", "BEEPLUS Shum Yip Financial Base (Hi-Tech Park Financial Base)"),
    ("WeWork Shenzhen UpperHills Loft", "WeWork UpperHills Loft"),
    ("Tian'an Cloud Valley", "Tian'an Cloud Park"),
    ("China Resources Building Tower D", "China Resources Land Tower D"),
    ("Conley City", "Kangli City"),
    ("Fugipark", "Fujipark"),
    ("Lehui Center", "Yuehui Center"),
    ("Spaces OCT Harbour Q Plex", "Spaces Q Plex (OCT)"),
]


OVR = json.loads((ROOT / "tools" / "i18n_overrides.json").read_text(encoding="utf-8")) if (ROOT / "tools" / "i18n_overrides.json").exists() else {}


def postfix(s, bucket=None, zh=None):
    if bucket and zh and bucket in OVR and zh in OVR[bucket]:
        return OVR[bucket][zh]
    s = html.unescape(s)
    for a, b in SUBS:
        # idempotent: skip once the target form is present, so re-running never
        # accumulates a prefix for rules whose output contains their input.
        if a in s and b not in s:
            s = s.replace(a, b)
    return s


def load(p, default):
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return default


def translate(text, cache):
    if text in cache:
        return cache[text]
    url = API.format(q=urllib.parse.quote(text))
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "sz-coworking-map/1.0"})
            r = json.load(urllib.request.urlopen(req, timeout=30))
            out = (r.get("responseData") or {}).get("translatedText")
            if r.get("responseStatus") == 200 and out:
                cache[text] = out.strip()
                return cache[text]
            if r.get("quotaFinished"):
                print("QUOTA FINISHED", flush=True)
                return None
        except Exception as e:  # noqa
            time.sleep(2 + attempt * 4)
    return None


def main():
    spaces = json.loads((ROOT / "data" / "spaces.json").read_text(encoding="utf-8"))["spaces"]
    metrics = json.loads((ROOT / "data" / "osm_metrics.json").read_text(encoding="utf-8"))
    cache = load(CACHE, {})

    buckets = {k: set() for k in ("name", "addr", "note", "view_note", "price_text", "tag", "station", "mall", "src_name")}
    for s in spaces:
        buckets["name"].add(s["name"])
        buckets["addr"].add(s["addr"])
        for f in ("note", "view_note", "price_text", "src_name"):
            if s.get(f):
                buckets[f].add(s[f])
        for t in s.get("tags") or []:
            buckets["tag"].add(t)
    for v in metrics.values():
        if v.get("st") and v["st"] not in SKIP:
            buckets["station"].add(v["st"])
        if v.get("mall"):
            buckets["mall"].add(v["mall"])

    out = load(OUT, {k: {} for k in buckets})
    todo = [(k, t) for k in buckets for t in sorted(buckets[k]) if t not in out.get(k, {})]
    print("unique strings:", sum(len(v) for v in buckets.values()), "todo:", len(todo), flush=True)

    lock = threading.Lock()
    fails = []

    def save():
        tmp = {k: {zz: postfix(vv, k, zz) for zz, vv in v.items()} for k, v in out.items()}
        CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
        OUT.write_text(json.dumps(tmp, ensure_ascii=False, indent=1), encoding="utf-8")

    def work(item):
        k, t = item
        if k in OVR and t in OVR[k]:
            return k, t, OVR[k][t]
        if t in cache:
            return k, t, cache[t]
        return k, t, translate(t, cache)

    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(work, it) for it in todo]
        done = 0
        for fut in as_completed(futs):
            k, t, en = fut.result()
            if en is None:
                fails.append((k, t))
                print("FAILED", k, t, flush=True)
                if len(fails) >= 5:
                    for f in futs:
                        f.cancel()
                    break
                continue
            with lock:
                out.setdefault(k, {})[t] = postfix(en, k, t)
                done += 1
                if done % 25 == 0:
                    print(f"{done}/{len(todo)} {k}: {t[:24]} -> {en[:60]}", flush=True)
                    save()

    save()
    print("done", sum(len(v) for v in out.values()), "failed", len(fails), flush=True)


if __name__ == "__main__":
    main()
