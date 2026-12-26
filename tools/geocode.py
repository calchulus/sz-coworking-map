#!/usr/bin/env python3
"""Geocode curated non-Chuangfugang spaces via Nominatim (cached, 1 req/s).

Adds lat/lng/geo/district to raw/curated_spaces.json.  Geo values:
  exact    - coordinate taken from a known landmark / OSM match supplied in the source list
  building - Nominatim matched a building / office / park name
  street   - Nominatim matched only a road or area
  approx   - district-centre fallback (flagged in the UI)
"""
import json, os, re, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "raw", "curated_spaces.json")
CACHE = os.path.join(HERE, "..", "raw", "geocode_cache.json")
UA = {"User-Agent": "sz-coworking-map/1.0 (geocoding; contact: local)"}
VIEWBOX = "113.68,22.92,114.68,22.38"  # left,top,right,bottom
DISTRICT_CENTER = {
    "福田": (22.541, 114.055), "罗湖": (22.548, 114.123), "南山": (22.533, 113.930),
    "宝安": (22.555, 113.883), "龙岗": (22.720, 114.246), "龙华": (22.655, 114.030),
    "盐田": (22.557, 114.236), "光明": (22.748, 113.902), "坪山": (22.691, 114.351),
    "大鹏": (22.596, 114.479),
}
IN_BBOX = lambda la, lo: 22.38 <= la <= 22.92 and 113.68 <= lo <= 114.68


def load_cache():
    if os.path.exists(CACHE):
        return json.load(open(CACHE, encoding="utf-8"))
    return {}


def save_cache(c):
    json.dump(c, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def search(q):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({
        "q": q, "format": "jsonv2", "limit": 5, "countrycodes": "cn",
        "accept-language": "zh-CN", "viewbox": VIEWBOX, "bounded": 1})
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def geocode(entries, cache):
    changed = False
    for e in entries:
        if e.get("lat") and e.get("lng"):
            e.setdefault("geo", "exact")
            continue
        best = None
        for q in e.get("q", []):
            if q not in cache:
                try:
                    cache[q] = search(q)
                except Exception as ex:  # keep going, retry next run
                    print("ERR", q, ex)
                    cache[q] = None
                changed = True
                time.sleep(1.1)
            for c in (cache.get(q) or []):
                la, lo = float(c["lat"]), float(c["lon"])
                if IN_BBOX(la, lo):
                    best = (la, lo, c, q)
                    break
            if best:
                break
        if best:
            la, lo, c, q = best
            e["lat"], e["lng"] = round(la, 6), round(lo, 6)
            name = c.get("name", "")
            e["geo"] = "building" if (c.get("class") in ("building", "office", "amenity", "landuse") or
                                      (name and len(name) >= 2)) else "street"
            e["geo_note"] = (c.get("display_name") or "")[:120]
            if not e.get("district"):
                m = re.search(r"(福田|罗湖|南山|宝安|龙岗|龙华|盐田|光明|坪山|大鹏)区", c.get("display_name", ""))
                if m:
                    e["district"] = m.group(1)
            e["geo_q"] = q
            print("OK ", e["id"], q, "->", e["lat"], e["lng"], e["geo"], "|", (c.get("display_name") or "")[:60])
        else:
            d = e.get("district") or "福田"
            la, lo = DISTRICT_CENTER.get(d, DISTRICT_CENTER["福田"])
            e["lat"], e["lng"] = round(la + 0.01, 6), round(lo + 0.01, 6)
            e["geo"] = "approx"
            e["geo_note"] = "district-centre fallback"
            print("MISS", e["id"], e.get("q"), "-> approx", d)
    if changed:
        save_cache(cache)


def main():
    entries = json.load(open(SRC, encoding="utf-8"))
    cache = load_cache()
    geocode(entries, cache)
    json.dump(entries, open(SRC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("done", len(entries))


if __name__ == "__main__":
    main()
