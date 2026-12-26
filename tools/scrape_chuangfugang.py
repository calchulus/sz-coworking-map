#!/usr/bin/env python3
"""Scrape 创富港 Shenzhen center list (city_id=202) from bzsns.com.cn.

The listing embeds data-lat/data-lng in Baidu (BD09) coordinates.
Output: raw/chuangfugang.json (converted to WGS84 later in build script).
"""
import json, re, time, urllib.request, html

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) sz-coworking-map/1.0"}
BASE = "https://www.bzsns.com.cn/space/office_service/city_id/202{}.html"

def get(url):
    for _ in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "ignore")
        except Exception as e:
            time.sleep(2)
    return ""

items = {}
for p in range(1, 17):
    url = BASE.format("" if p == 1 else f"/p/{p}")
    h = get(url)
    cards = re.findall(r'<div class="office_service_list_item" data-lat="([\d.]+)" data-lng="([\d.]+)" data-id="(\d+)">(.*?)查看详情', h, re.S)
    if not cards:
        print("page", p, "no cards", len(h)); break
    for lat, lng, sid, body in cards:
        def pick(cls):
            m = re.search(r'class="%s"[^>]*>(.*?)</' % cls, body, re.S)
            return html.unescape(re.sub(r"<[^>]+>", "", m.group(1)).strip()) if m else ""
        name = pick("office_service_list_item_right_title")
        addr = pick("office_service_list_item_right_addres_text")
        metro = re.search(r'office_service_address_juli[^>]*>(.*?)</', body, re.S)
        metro = html.unescape(re.sub(r"<[^>]+>", "", metro.group(1)).strip()) if metro else ""
        tags = re.findall(r'office_service_biaoqian[^>]*>\s*<span[^>]*>([^<]+)', body)
        items[sid] = {"sid": int(sid), "name": name, "addr": addr, "metro": metro,
                      "tags": [html.unescape(t).strip() for t in tags],
                      "lat_bd": float(lat), "lng_bd": float(lng)}
    print("page", p, "cards", len(cards), "total", len(items))
    time.sleep(0.4)

out = sorted(items.values(), key=lambda x: x["sid"])
json.dump(out, open("raw/chuangfugang.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", len(out))
