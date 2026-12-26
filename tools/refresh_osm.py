#!/usr/bin/env python3
"""Enrich data/spaces.json with OSM/OSRM metrics -> data/osm_metrics.json

For every space:
  metro   - nearest subway entrance(s): station, exit, lines, foot distance (OSRM routed-foot),
            tier 1 (<=350m) / 2 (<=550m) / 3 (route ok) / 4 (straight-line estimate only)
  malls   - nearest shopping mall km + count within 1 km (OSM shop=mall|department_store)
  food    - restaurants/cafes count within 500 m and 800 m (OSM amenity=restaurant|cafe|fast_food)
  drive   - OSRM driving distance/time to airport, Huaqiangbei, nearest factory cluster, nearest border port

Caches raw Overpass pulls in raw/osm_*.json so re-runs only repeat OSRM queries.
Usage: python3 tools/refresh_osm.py [--force]
"""
import json, math, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "raw")
OUT = os.path.join(HERE, "..", "data", "osm_metrics.json")
SPACES = os.path.join(HERE, "..", "data", "spaces.json")
UA = {"User-Agent": "sz-coworking-map/1.0 (osm refresh)"}
OVERPASS = "https://overpass-api.de/api/interpreter"
FOOT_TABLE = "https://routing.openstreetmap.de/routed-foot/table/v1/foot/"
FOOT_ROUTE = "https://routing.openstreetmap.de/routed-foot/route/v1/foot/{lng1},{lat1};{lng2},{lat2}?overview=false"
DRIVE_TABLE = "https://router.project-osrm.org/table/v1/driving/"
BBOX = "22.38,113.68,22.92,114.68"
SZ_AREA = 'area["name"="深圳市"]["boundary"="administrative"]->.a;'

# name, lat, lng
DESTS = [
    ("airport", "深圳宝安国际机场T3", 22.63930, 113.81070),
    ("hqb", "华强北·赛格广场", 22.54397, 114.08235),
    ("f:宝安福永·沙井", "工厂带 宝安福永·沙井", 22.71000, 113.82000),
    ("f:龙华观澜·大浪", "工厂带 龙华观澜·大浪", 22.70000, 114.02000),
    ("f:富士康龙华", "工厂 富士康龙华科技园", 22.65150, 114.04100),
    ("f:坂田华为", "工厂 坂田华为基地", 22.65760, 114.05600),
    ("f:坪山比亚迪", "工厂 坪山比亚迪", 22.68250, 114.35450),
    ("f:东莞长安", "工厂带 东莞长安", 22.81500, 113.80500),
    ("f:东莞松山湖", "工厂带 东莞松山湖", 23.02000, 113.90000),
    ("p:福田口岸", "口岸 福田口岸", 22.51840, 114.06400),
    ("p:深圳湾口岸", "口岸 深圳湾口岸", 22.50600, 113.94540),
    ("p:罗湖口岸", "口岸 罗湖口岸", 22.53101, 114.11339),
    ("p:蛇口邮轮中心", "口岸 蛇口邮轮中心", 22.47200, 113.90800),
]


def hav(a, b):
    R = 6371000
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    x = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))


def overpass(query):
    req = urllib.request.Request(OVERPASS, data=("data=" + urllib.parse.quote(query)).encode(), headers=UA)
    with urllib.request.urlopen(req, timeout=240) as r:
        return json.load(r)["elements"]


def cached(name, fn, force=False):
    p = os.path.join(RAW, name)
    if os.path.exists(p) and not force:
        return json.load(open(p, encoding="utf-8"))
    data = fn()
    json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return data


def get_json(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def load_subway(force=False):
    def fetch():
        stations = []
        for x in overpass('[out:json][timeout:150];%s(nwr["railway"="station"]["subway"="yes"](area.a);'
                          'nwr["public_transport"="station"]["subway"="yes"](area.a););out center tags;' % SZ_AREA):
            t = x.get("tags", {})
            la, lo = x.get("lat") or (x.get("center") or {}).get("lat"), x.get("lon") or (x.get("center") or {}).get("lon")
            if t.get("name") and la and t.get("subway") == "yes":
                stations.append([t["name"], la, lo])
        entr = []
        for x in overpass('[out:json][timeout:150];%s(node["railway"="subway_entrance"](area.a););out;' % SZ_AREA):
            t, la, lo = x.get("tags", {}), x.get("lat"), x.get("lon")
            if la is None:
                continue
            entr.append({"lat": la, "lon": lo, "ref": (t.get("ref") or "").strip(), "name": t.get("name", "")})
        rels = overpass('[out:json][timeout:150];%s(rel["route"="subway"](area.a););out body;' % SZ_AREA)
        ids = sorted({str(m["ref"]) for r in rels for m in r.get("members", []) if m["type"] == "node"})
        stop_names = {}
        for i in range(0, len(ids), 400):
            chunk = ids[i:i + 400]
            for x in overpass("[out:json][timeout:120];node(id:%s);out tags;" % ",".join(chunk)):
                stop_names[str(x["id"])] = x.get("tags", {}).get("name")
        lines = {}
        for r in rels:
            ref = r.get("tags", {}).get("ref", "")
            for m in r.get("members", []):
                n = stop_names.get(str(m["ref"]))
                if m["type"] == "node" and n:
                    lines.setdefault(n, set()).update(ref.split(";"))
        return {"stations": stations, "entrances": entr, "lines": {k: sorted(v) for k, v in lines.items()}}

    return cached("osm_subway.json", fetch, force)


def assign_entrances(sub):
    """entrance -> nearest station (<=550 m) + exit ref."""
    stations = sub["stations"]
    out = []
    for e in sub["entrances"]:
        best, bd = None, 1e9
        for s in stations:
            d = hav((e["lat"], e["lon"]), (s[1], s[2]))
            if d < bd:
                best, bd = s, d
        if best and bd <= 550:
            ref = e["ref"]
            if not ref and e["name"]:
                parts = e["name"].replace("出口", "").replace("站", " ").split()
                ref = parts[-1][:4] if parts else ""
            out.append({"lat": e["lat"], "lon": e["lon"], "exit": ref, "station": best[0]})
    return out


def load_malls(force=False):
    def fetch():
        els = overpass('[out:json][timeout:150];(nwr["shop"~"mall|department_store"](%s););out center tags;' % BBOX)
        out = []
        for x in els:
            t = x.get("tags", {})
            la, lo = x.get("lat") or (x.get("center") or {}).get("lat"), x.get("lon") or (x.get("center") or {}).get("lon")
            if la and (t.get("name") or t.get("shop") == "mall"):
                out.append({"name": t.get("name", ""), "lat": la, "lon": lo})
        return out

    return cached("osm_malls.json", fetch, force)


def load_food(force=False):
    def fetch():
        els = overpass('[out:json][timeout:200];(nwr["amenity"~"restaurant|cafe|fast_food"](%s););out center;' % BBOX)
        out = []
        for x in els:
            la, lo = x.get("lat") or (x.get("center") or {}).get("lat"), x.get("lon") or (x.get("center") or {}).get("lon")
            if la:
                out.append([la, lo])
        return out

    return cached("osm_food.json", fetch, force)


def foot_table(a, b):
    """a,b: lists of (lat,lng); returns list of distances (m) same length, None when failed."""
    n = len(a)
    coords = ";".join("%.6f,%.6f" % (x[1], x[0]) for x in a + b)
    url = (FOOT_TABLE + coords + "?sources=" + ";".join(str(i) for i in range(n)) +
           "&destinations=" + ";".join(str(i) for i in range(n, 2 * n)) + "&annotations=distance")
    for _ in range(2):
        try:
            r = get_json(url, 60)
            if r.get("code") == "Ok":
                m = r["distances"]
                return [m[i][i] if m[i][i] is not None else None for i in range(n)]
        except Exception as ex:
            print("foot table retry:", ex)
            time.sleep(2)
    return [None] * n


def foot_single(a, b):
    for _ in range(3):
        try:
            r = get_json(FOOT_ROUTE.format(lat1=a[0], lng1=a[1], lat2=b[0], lng2=b[1]), 30)
            if r.get("code") == "Ok":
                return r["routes"][0]["distance"]
        except Exception:
            time.sleep(1)
    return None


def drive_table(sources, dests):
    """sources: list of (lat,lng); dests: list of (lat,lng). returns list of lists of (dist_m, dur_s)."""
    n, k = len(sources), len(dests)
    coords = ";".join("%.6f,%.6f" % (x[1], x[0]) for x in sources + dests)
    url = (DRIVE_TABLE + coords + "?sources=" + ";".join(str(i) for i in range(n)) +
           "&destinations=" + ";".join(str(i) for i in range(n, n + k)) + "&annotations=distance,duration")
    for _ in range(3):
        try:
            r = get_json(url, 90)
            if r.get("code") == "Ok":
                return [[(r["distances"][i][j], r["durations"][i][j]) for j in range(k)] for i in range(n)]
        except Exception as ex:
            print("drive table retry:", ex)
            time.sleep(2)
    return None


def main():
    force = "--force" in sys.argv
    spaces = json.load(open(SPACES, encoding="utf-8"))["spaces"]
    sub = load_subway(force)
    entr = assign_entrances(sub)
    lines = sub["lines"]
    malls = load_malls(force)
    food = load_food(force)
    print("entrances:", len(entr), "malls:", len(malls), "food:", len(food))

    out = {}

    # ---------- metro: pick up to 2 exit candidates per space ----------
    cands = {}
    pairs = []
    for s in spaces:
        p = (s["lat"], s["lng"])
        cs, seen = [], set()
        for e in sorted(entr, key=lambda e: hav(p, (e["lat"], e["lon"]))):
            k = (e["station"], e["exit"])
            if k in seen:
                continue
            seen.add(k)
            cs.append(e)
            if len(cs) == 2:
                break
        cands[s["id"]] = cs
        for e in cs:
            pairs.append((p, (e["lat"], e["lon"])))

    print("foot pairs:", len(pairs))
    walk_res = []
    B = 40
    for i in range(0, len(pairs), B):
        chunk = pairs[i:i + B]
        res = foot_table([c[0] for c in chunk], [c[1] for c in chunk])
        for (a, b), d in zip(chunk, res):
            if d is None:
                d = foot_single(a, b)
                time.sleep(0.3)
            walk_res.append(d)
        print("  walk batch", i, "/", len(pairs), flush=True)

    idx = 0
    for s in spaces:
        p = (s["lat"], s["lng"])
        cs = cands[s["id"]]
        entry = {}
        if cs:
            best = None
            for c in cs:
                w = walk_res[idx]
                idx += 1
                if w is not None and (best is None or w < best[1]):
                    best = (c, w)
            if best:
                c, route = best
                straight = round(hav(p, (c["lat"], c["lon"])))
                if route < straight:  # snapping artefact: walking >= straight-line
                    route = straight
                precise = s.get("geo") in ("exact", "building", "street")
                ok = precise and straight and route <= 2.6 * straight and route <= 2500
                walk = round(route) if ok else int(round(straight * 1.3 / 10) * 10)
                tier = (1 if walk <= 350 else 2 if walk <= 550 else 3) if ok else 4
                entry.update({"st": c["station"], "exit": c["exit"],
                              "line": "/".join(lines.get(c["station"], [])) or "?",
                              "walk": walk, "straight": straight, "kind": "route" if ok else "est",
                              "tier": tier, "walk_min": max(1, round(walk / 80))})
        out[s["id"]] = entry

    # ---------- malls & food ----------
    for s in spaces:
        p = (s["lat"], s["lng"])
        ds = [hav(p, (m["lat"], m["lon"])) for m in malls]
        if ds:
            j = min(range(len(ds)), key=lambda i: ds[i])
            out[s["id"]].update({"mall": malls[j]["name"], "mall_m": round(ds[j]), "mall_km": round(ds[j] / 1000, 1),
                                  "mall_n": sum(1 for d in ds if d <= 1000)})
        fn = sum(1 for f in food if abs(f[0] - p[0]) < 0.006 and abs(f[1] - p[1]) < 0.006 and hav(p, (f[0], f[1])) <= 500)
        fn8 = sum(1 for f in food if abs(f[0] - p[0]) < 0.009 and abs(f[1] - p[1]) < 0.009 and hav(p, (f[0], f[1])) <= 800)
        out[s["id"]].update({"food500": fn, "food800": fn8})

    # ---------- driving ----------
    dests = [(d[2], d[3]) for d in DESTS]
    print("driving table batches...")
    B = 80
    for i in range(0, len(spaces), B):
        chunk = spaces[i:i + B]
        res = drive_table([(s["lat"], s["lng"]) for s in chunk], dests)
        if not res:
            print("  driving batch failed", i)
            continue
        for s, row in zip(chunk, res):
            e = out[s["id"]]
            p = (s["lat"], s["lng"])
            d_air, d_hqb = row[0], row[1]
            fk = [(DESTS[j][0][2:], row[j]) for j in range(2, 9)]
            pk = [(DESTS[j][0][2:], row[j]) for j in range(9, 13)]
            fbest = min(fk, key=lambda t: t[1][0] if t[1][0] is not None else 1e12)
            pbest = min(pk, key=lambda t: t[1][0] if t[1][0] is not None else 1e12)
            e.update({
                "air_km": round(d_air[0] / 1000, 1), "air_min": round(d_air[1] / 60),
                "air_s_km": round(hav(p, dests[0]) / 1000, 1),
                "hqb_km": round(d_hqb[0] / 1000, 1), "hqb_min": round(d_hqb[1] / 60),
                "hqb_s_km": round(hav(p, dests[1]) / 1000, 1),
                "fac": fbest[0], "fac_km": round(fbest[1][0] / 1000, 1), "fac_min": round(fbest[1][1] / 60),
                "fac_s_km": round(min(hav(p, dests[j]) for j in range(2, 9)) / 1000, 1),
                "port": pbest[0], "port_km": round(pbest[1][0] / 1000, 1), "port_min": round(pbest[1][1] / 60),
                "port_s_km": round(min(hav(p, dests[j]) for j in range(9, 13)) / 1000, 1),
            })
        print("  drive batch", i, "/", len(spaces), flush=True)

    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n_metro = sum(1 for v in out.values() if "st" in v)
    print("wrote", OUT, "spaces with metro:", n_metro, "/", len(spaces))


if __name__ == "__main__":
    main()
