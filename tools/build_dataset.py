#!/usr/bin/env python3
"""Merge raw sources into data/spaces.json.

Inputs
  raw/chuangfugang.json    - 128 Shenzhen centres scraped from bzsns.com.cn (Baidu BD09 coords)
  raw/curated_spaces.json  - hand-curated non-Chuangfugang spaces (WGS84 coords from Nominatim/OSM)
  raw/osm_districts.json   - Shenzhen district boundaries (Overpass, used for missing districts)

Output
  data/spaces.json         - unified list ready for index.html + tools/refresh_osm.py
"""
import json, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "raw")
OUT = os.path.join(HERE, "..", "data", "spaces.json")

# ---------- BD09 -> GCJ02 -> WGS84 ----------
X_PI = math.pi * 3000.0 / 180.0
A, EE = 6378245.0, 0.00669342162296594323


def _tl(lng, lat):
    r = -100.0 + 2.0 * lng + 3.0 * lat + 0.2 * lat * lat + 0.1 * lng * lat + 0.2 * math.sqrt(abs(lng))
    r += (20.0 * math.sin(6.0 * lng * math.pi) + 20.0 * math.sin(2.0 * lng * math.pi)) * 2.0 / 3.0
    r += (20.0 * math.sin(lat * math.pi) + 40.0 * math.sin(lat / 3.0 * math.pi)) * 2.0 / 3.0
    r += (160.0 * math.sin(lat / 12.0 * math.pi) + 320 * math.sin(lat * math.pi / 30.0)) * 2.0 / 3.0
    return r


def _tg(lng, lat):
    r = 300.0 + lng + 2.0 * lat + 0.1 * lng * lng + 0.1 * lng * lat + 0.1 * math.sqrt(abs(lng))
    r += (20.0 * math.sin(6.0 * lng * math.pi) + 20.0 * math.sin(2.0 * lng * math.pi)) * 2.0 / 3.0
    r += (20.0 * math.sin(lng * math.pi) + 40.0 * math.sin(lng / 3.0 * math.pi)) * 2.0 / 3.0
    r += (150.0 * math.sin(lng / 12.0 * math.pi) + 300.0 * math.sin(lng / 30.0 * math.pi)) * 2.0 / 3.0
    return r


def bd09_to_wgs84(lng, lat):
    x, y = lng - 0.0065, lat - 0.006
    z = math.sqrt(x * x + y * y) - 0.00002 * math.sin(y * X_PI)
    th = math.atan2(y, x) - 0.000003 * math.cos(x * X_PI)
    lng, lat = z * math.cos(th), z * math.sin(th)
    dlng, dlat = _tg(lng - 105.0, lat - 35.0), _tl(lng - 105.0, lat - 35.0)
    rad = lat / 180.0 * math.pi
    magic = 1 - EE * math.sin(rad) ** 2
    sm = math.sqrt(magic)
    dlat = (dlat * 180.0) / ((A * (1 - EE)) / (magic * sm) * math.pi)
    dlng = (dlng * 180.0) / (A / sm * math.cos(rad) * math.pi)
    return round(lng - dlng, 6), round(lat - dlat, 6)


# ---------- district boundaries ----------
def load_districts():
    p = os.path.join(RAW, "osm_districts.json")
    if not os.path.exists(p):
        return {}
    out = {}
    for rel in json.load(open(p, encoding="utf-8"))["elements"]:
        t = rel.get("tags", {})
        if t.get("admin_level") != "6":
            continue
        name = t.get("name", "").replace("区", "")
        ways = []
        for m in rel.get("members", []):
            if m.get("role") == "outer" and m.get("geometry"):
                ways.append([(g["lat"], g["lon"]) for g in m["geometry"]])
        out[name] = stitch_rings(ways)
    return out


def stitch_rings(ways):
    """Join OSM member ways (split at junctions) into closed rings."""
    ways = [w for w in ways if len(w) >= 2]
    rings = []
    while ways:
        ring = ways.pop(0)
        changed = True
        while changed and ring[0] != ring[-1]:
            changed = False
            for i, w in enumerate(ways):
                if w[0] == ring[-1]:
                    ring += w[1:]
                elif w[-1] == ring[-1]:
                    ring += w[::-1][1:]
                elif w[-1] == ring[0]:
                    ring = w[:-1] + ring
                elif w[0] == ring[0]:
                    ring = w[::-1][:-1] + ring
                else:
                    continue
                ways.pop(i)
                changed = True
                break
        if ring[0] == ring[-1]:
            rings.append(ring)
    return rings


def in_ring(lat, lng, ring):
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        yi, xi = ring[i]
        yj, xj = ring[j]
        if (yi > lat) != (yj > lat) and lng < (xj - xi) * (lat - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def district_of(lat, lng, districts):
    for name, rings in districts.items():
        for r in rings:
            if in_ring(lat, lng, r):
                return name
    return ""


# ---------- 创富港 helpers ----------
AREA_RULES = [
    ("华强北", ["华强北", "赛格", "深纺", "佳和", "雷圳", "兴华大厦", "电子科技"]),
    ("车公庙", ["车公庙", "天安数码城", "泰然", "创新科技广场", "苍松", "天吉", "天祥"]),
    ("科技园", ["科技园", "科苑", "高新", "科兴", "方大", "金融科技", "中钢科技"]),
    ("蛇口", ["蛇口", "南海大道", "太子路", "海上世界", "赤湾", "水湾", "招商局港口"]),
    ("前海", ["前海", "临海大道", "海运", "自贸西街"]),
    ("后海", ["后海", "文心五路", "海德", "闽泰"]),
    ("坂田", ["坂田", "天安云谷", "岗头", "五和"]),
    ("福田CBD", ["金田路", "福华路", "彩田路", "现代商务", "东方新天地", "华融大厦", "星河世纪"]),
    ("福保", ["保税区"]),
    ("八卦岭", ["八卦", "笋岗"]),
    ("布吉/南湾", ["布吉", "南湾", "1983创意小镇", "大芬", "金利", "振兴大厦", "富基帕克"]),
    ("龙华", ["龙华", "民治", "清湖", "大浪", "龙园"]),
    ("宝安西乡", ["西乡", "固戍", "宝民", "宝安"]),
    ("沙井", ["沙井"]),
    ("龙岗中心城", ["龙岗", "龙城", "大运", "龙平", "清林"]),
    ("横岗", ["横岗"]),
    ("罗湖", ["罗湖", "国贸", "老街", "大剧院", "东门", "湖贝", "新秀", "黄贝岭", "金丰城", "百货广场"]),
    ("盐田", ["盐田", "海山", "海景二路"]),
]
VIEW2 = {
    "东方新天地": "岗厦北/福田CBD高层景观（16–20楼）",
    "海运中心": "前海临海高层，海景/妈湾视野",
    "海运口岸": "前海临海，海景/妈湾视野",
    "现代商务大厦": "会展中心CBD高层（28/31楼）",
    "壹海国际": "盐田海景二路，海山站旁海景",
    "招商局港口大厦": "蛇口太子路/海上世界，海景潜力",
    "前海香缤": "前海合作区高层（3–20楼）",
}
VIEW1 = ["天祥大厦", "汉京国际", "花样年美年", "西海明珠", "海外联谊", "百货广场", "金丰城", "瑞思国际",
         "永新汇", "闽泰大厦", "西海岸大厦", "科兴科学园", "方大大厦", "金融科技大厦", "天安云谷",
         "同方信息港", "华融大厦", "山灵数码", "中钢科技园", "东乐大厦", "富临大酒店", "广银大厦"]
CORE_DISTRICTS = {"福田", "南山", "罗湖"}

# manual coordinate overrides discovered during QA (sid -> (lat, lng, note))
CFG_OVERRIDE = {
    39929: (22.5438, 114.0802, "地址在华强北佳和华强大厦；源站坐标误落在车公庙，按同楼 32484 校正"),
    75168: (22.5375, 114.0105, "源站坐标缺失；按竹子林四路/紫竹七道片区近似"),
}


def area_tags(text):
    tags = []
    for name, kws in AREA_RULES:
        if any(k in text for k in kws):
            tags.append(name)
    return tags


def parse_floor(name):
    # Only treat a parenthesised number as a floor when it carries a floor marker.
    # Bare numbers like (1201)/(405)/(107) are room/unit codes, not floors.
    t = name.replace("（", "(").replace("）", ")")
    sep = lambda g: g.replace("、", "/").replace("，", "/").replace(",", "/")
    for inner in re.findall(r"\(([^)]*)\)", t):
        # number(s) + 楼/层: (13楼) (2、3、4楼) (1-3楼) (3楼A区) (5栋5楼)
        m = re.search(r"(\d+(?:[、,，]\d+)*(?:-\d+)?)\s*(?:楼|层)", inner)
        if m:
            return f"{sep(m.group(1))}F"
        # number(s) + F: (12F)
        m = re.search(r"(\d+(?:[、,，]\d+)*(?:-\d+)?)\s*[Ff]$", inner)
        if m:
            return f"{sep(m.group(1))}F"
        # floor+unit code: (9B1) (6B2) (2D1) -> floor 9/6/2
        m = re.fullmatch(r"(\d+)[A-Za-z]\d+", inner)
        if m:
            return f"{m.group(1)}F"
    return ""


def build_cf(districts):
    raw = json.load(open(os.path.join(RAW, "chuangfugang.json"), encoding="utf-8"))
    out = []
    for r in raw:
        if r["sid"] == 2654 or "测试" in r["name"]:
            continue
        lat, lng, geo, note = None, None, "", ""
        if r["sid"] in CFG_OVERRIDE:
            la, lo, note = CFG_OVERRIDE[r["sid"]]
            lat, lng, geo = la, lo, "approx"
        elif r.get("lat_bd") and r.get("lng_bd"):
            lng, lat = bd09_to_wgs84(r["lng_bd"], r["lat_bd"])
            geo = "building"
        if lat is None:
            continue
        m = re.search(r"(福田|罗湖|南山|宝安|龙岗|龙华|盐田|光明|坪山|大鹏)区", r["addr"])
        district = m.group(1) if m else district_of(lat, lng, districts)
        text = r["name"] + " " + r["addr"]
        v, vnote = 0, ""
        for k, note_v in VIEW2.items():
            if k in text:
                v, vnote = 2, note_v
                break
        if v == 0 and any(k in text for k in VIEW1):
            v, vnote = 1, "楼宇/楼层景观潜力（参考）"
        atags = area_tags(text)
        station_hint = re.sub(r"^近|地铁站.*$", "", r.get("metro", "").replace("站", "")) or ""
        tags = atags[:2] + [t for t in ["预算型", "多网点", "近地铁"] if t == "近地铁"]
        if v >= 2:
            tags.append("景观潜力")
        if any(a in ("华强北",) for a in atags):
            tags.append("华强北采购")
        pmin = 800 if district in CORE_DISTRICTS else 500
        out.append({
            "id": f"cf{r['sid']}", "brand": "创富港", "name": r["name"], "addr": r["addr"],
            "district": district, "lat": round(lat, 6), "lng": round(lng, 6), "geo": geo,
            "floor": parse_floor(r["name"]), "pmin": pmin, "pmax": None, "pkind": "month", "est": True,
            "price_text": f"¥{pmin} 起/人/月（估算；品牌起价 ¥500，1人间 ¥1,080 起）",
            "view": v, "view_note": vnote, "tags": tags, "proto": False,
            "hint": station_hint, "note": note, "metro_src": r.get("metro", ""),
            "src": "https://www.bzsns.com.cn/space/office_service/city_id/202.html",
            "src_name": "创富港官网（bzsns.com.cn）",
        })
    return out


def build_curated():
    items = json.load(open(os.path.join(RAW, "curated_spaces.json"), encoding="utf-8"))
    out = []
    for e in items:
        out.append({
            "id": e["id"], "brand": e["brand"], "name": e["name"], "addr": e["addr"],
            "district": e.get("district", ""), "lat": e["lat"], "lng": e["lng"], "geo": e.get("geo", "building"),
            "floor": e.get("floor", ""), "pmin": e.get("pmin"), "pmax": e.get("pmax"),
            "pkind": e.get("pkind", "ask"), "est": bool(e.get("est", False)),
            "price_text": e.get("price_text", "询价"), "view": e.get("view", 0),
            "view_note": e.get("view_note", ""), "tags": e.get("tags", []), "proto": bool(e.get("proto", False)),
            "hint": e.get("hint", ""), "note": e.get("note", ""),
            "src": e.get("src", ""), "src_name": e.get("src_name", ""),
        })
    return out


def main():
    districts = load_districts()
    spaces = build_curated() + build_cf(districts)
    # sanity: drop anything outside Shenzhen bbox
    spaces = [s for s in spaces if 22.38 <= s["lat"] <= 22.92 and 113.68 <= s["lng"] <= 114.68]
    missing_district = [s["id"] for s in spaces if not s["district"]]
    meta = {"city": "深圳", "generated": "2026-12-26", "n": len(spaces), "missing_district": missing_district}
    json.dump({"meta": meta, "spaces": spaces}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT, len(spaces), "spaces; missing district:", len(missing_district))
    from collections import Counter
    print(Counter(s["brand"] for s in spaces))
    print(Counter(s["district"] for s in spaces))


if __name__ == "__main__":
    main()
