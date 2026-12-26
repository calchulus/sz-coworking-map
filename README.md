# 深圳联合办公地图 · Shenzhen coworking map

Searchable, self-contained HTML app for coworking (联合办公 / 共享办公), OPC (一人公司) and
maker/incubator spaces in Shenzhen: **211 points**, with prices, metro exit + walking distance,
views, mall/restaurant density, and driving distance/time to the airport, factory belts and
Hong Kong ports — built to answer "where should a hardware team sit?".

Modelled on the approach of [`calchulus/sz-mini-storage`](https://github.com/calchulus/sz-mini-storage):
searchable filterable list + Leaflet map + inline SVG fallback + brand comparison + coverage gaps
+ a re-runnable OSM refresh script.

**Open `index.html`** — no build step, no server needed. Internet is only required for the
OpenStreetMap basemap tiles; if Leaflet/tiles fail to load, the page falls back to an inline
SVG dot map and search / filter / list keep working.

**Bilingual EN / 中文** — the **EN / 中文** button at the top-right switches the whole app. Every
visible string is translated: header, stats, filters, sort options, cards, map popups, brand
comparison, coverage gaps, hardware guide (including clickable picks and their search labels),
caveats, methodology, sources, and the data itself (space names, addresses, notes, view notes,
price text, tags, metro stations, malls, source names, factory/port labels). The choice persists
in `localStorage` (`szcw_lang`). Guide chips search in the language currently shown, so the
search box stays in that language; search matches both Chinese and English text either way.

## Features

- Full-text search over name, brand, district, address, metro station, exit, line, price, tags, note, mall name
- Filters: metro-distance tier (★★★ ≤350m / ★★ 350–550m / ★ 550m+ / 步距估算), brand/type, district, metro line,
  budget (≤¥800, ≤¥1,500, has monthly price, policy/free-rent), view level (★★+ / any potential), 可打样/中试
- Sorting: default (metro + view), rent low→high, nearest airport / factory / 华强北 / port / mall, most restaurants,
  best views, shortest walk
- Each card: brand, district, floor, view badge, metro station + exit + lines + walking minutes, rent,
  airport / nearest factory belt / nearest port / 华强北 (km), nearest mall + m + malls within 1 km, restaurants
  within 500 m / 800 m, tags, note, address
- Leaflet map with brand-coloured markers (dashed + translucent = estimated walk), popups, card↔marker sync
- Brand comparison panel (10 brands/types), coverage-gap notes, **hardware use-case guide** (clickable picks
  set the search or sort), price caveats, methodology + sources
- **English / Chinese toggle** (top-right, `szcw_lang`): full UI + data translation (`data/i18n_en.json`),
  see "Bilingual notes" below

## What "211" is

| brand / type | n | price (per person / month unless noted) | note |
|---|---:|---|---|
| 创富港 | 127 | ¥500–800 起 **estimated** (1-person room ¥1,080 起, daily ¥50 起) | densest; 福田 44 / 南山 29 / 龙岗 20 / 罗湖 12 / 宝安 12 / 龙华 9 / 盐田 1 |
| Regus | 22 | ¥30–110 /day 起 ≈ ¥630–2,310 (24-month basis); 8 询价 | 平安 IFC 85F, 地王, 中洲 SCC, 前海世茂 58F, 梧桐岛, 大悦城, 华阳中心 … |
| Ucommune | 17 | ¥400–2,200 (third-party directory, verify) | 南山 11 / 福田 3 / 龙岗 2 / 龙华 1 / 盐田 1 |
| OPC (一人公司社区) | 16 | mostly free rent / subsidy, ≤¥1,000 | 华强北, 模力营 (2 yr)，π创, 璞跃, 南太云创谷 (12 mo), 光引粒, 坂田 5 个, 坪山, 天使荟, 深圳北站 |
| 创客/孵化 | 6 | 柴火 ¥1,500; others project/policy | 柴火, 创速工坊, 梦工场, 赛格众创, 智方舟, 大公坊 |
| 本地/其他 | 7 | ¥936–1,730 or 询价 | 企创·星河世纪, TEAM PLACE, 源创, 众里·宝体, 意领, 溢空间, 星火空间 |
| WeWork | 5 | ¥2,000–2,742 | TCL, 康佳, 威新, 华润置地 D 座, 深业上城 Loft |
| BEEPLUS | 5 | ¥800–940 起; 3 询价 | G&G, 深业金融基地, 湾区数字, City+ 深业泰然, 深业新场 |
| TEC 德事 | 3 | ¥2,000–3,966; 1-person suite ¥3,000–5,000 | 春笋, 钻石塔, 嘉里建设广场 |
| Spaces | 3 | 询价 (IWG, co-located with Regus) | 安联, 侨城坊, 泰华梧桐中心 |

Districts: 南山 66 · 福田 63 · 龙岗 29 · 宝安 18 · 罗湖 17 · 龙华 13 · 盐田 2 · 光明 2 · 坪山 1 · **大鹏 0**.

## Key findings

- **Transit**: 69 points are ≤350 m from a metro exit (39 of them 创富港); 33 more are 350–550 m.
  The shortest verified walks: BEEPLUS 深业新场 → 雪象 A ~37 m, 金丰城大厦 B 座 / 永新汇 → 大剧院 G / 南油西 C ~42 m,
  雷格斯 永新汇中心 → 南油西 C ~50 m, WeWork TCL → 高新园 C ~54 m, 深纺大厦 B 座 → 华强北 A ~59 m.
- **Views (★★+ = 38, ★★★ = 9)**: 平安 IFC 85F, 地王大厦, 前海世茂 58F, 中洲 SCC, TEC 春笋, TEC 钻石塔,
  优客工场 阿里云大厦, 东部华侨城·天麓, 梧桐岛 — all are Regus/TEC/Ucommune, i.e. top-floor views come at
  ¥2,000+/mo or Regus day-pass prices.
- **Malls / food**: 百货广场大厦 (罗湖) has 22 malls within 1 km; 海外联谊大厦 21; 东乐大厦 16; 招商局港口大厦 12.
  Most restaurants within 500 m: 前海HOP 72, 新时代广场 54, 招商局港口大厦 54, 深纺大厦 49.
- **Airport (SZX T3)**: 宝安的 泰华梧桐中心 (Regus/Spaces) 6.9 km / 9 min, 梧桐岛 7.4 km, 置富广场 8.4 km;
  南山科技园–前海 ~20–27 km, 龙岗/坪山 40–60 km.
- **Factory belts** (nearest anchor in the driving matrix): 坂田华为 — 天安云谷 1.5 km, 天安云谷 OPC 1.6 km,
  金荣达 OPC 1.7 km; 富士康龙华 — 东盟大厦 2.3 km, 星火空间 2.7 km; 福永·沙井 — 巨基工业园 8.4 km;
  坪山比亚迪 — 坪山 AI 未来营 8.5 km; 观澜·大浪 closest is 光引粒 at 12.2 km (no branded space in the belt).
- **Ports**: 罗湖口岸 — 富临大酒店 1.4 km; 福田口岸/河套 — 优客工场 中天元 1.8 km; 深圳湾口岸 — TEC 钻石塔 /
  阿里云 1.9 km; 蛇口邮轮中心 — 新时代广场 1.9 km.
- **Cheapest listed**: Ucommune 松禾·深圳湾创业广场 / 锦绣科学园 ¥400, 蜂巢 ¥500, 中兴工业城 ¥544,
  中钢/数码/嘉鸿泰/东部华侨城 ¥600; Regus 创维海外 / 梧桐岛 ¥30/day ≈ ¥630; 创富港 ¥500–800 起 (est).

## Hardware use-case guide (also clickable in the app)

| work need | where to look |
|---|---|
| 华强北采购 / 元器件 | 华强北OPC社区, 复兴世纪大厦, 智方舟, 赛格众创空间, 汉国中心 Regus, 创富港 佳和/深纺/兴华大厦 |
| 代工 · 坂田华为 | 天安云谷 OPC + 一期, 金荣达 OPC, 星河WORLD OPC, BEEPLUS 深业新场, 乐荟中心 |
| 代工 · 富士康龙华 / 清湖 / 观澜大浪 | 星火空间·大唐时代, 创富港 东盟大厦 / 美丽AAA / 国鸿大厦 / 新城市花园, 光引粒 (观澜/大浪 belt itself has no branded space — 光引粒 12 km is the closest) |
| 代工 · 宝安福永 / 沙井 | 创富港 巨基工业园, Regus 大悦城 / 梧桐岛, 泰华梧桐中心, 前海HOP |
| 代工 · 坪山比亚迪 / 东莞长安 / 松山湖 | 坪山AI未来营 8.5 km; 富德中心 / 万汇大厦 (龙岗中心城–坪地) 12–14 km; Dongguan has no coworking entries — use 宝安北部, 光明 or 坪山 + drive |
| 快速打样 / 中试 | 柴火 (3D print / SMT / CNC, ¥1,500), 创速工坊 (手板 / NPI line), 智方舟 (CEC prototyping), 赛格众创, 大公坊, 坪山AI未来营 |
| 出差 / 机场 | 泰华梧桐中心, 梧桐岛, 大悦城, 前海HOP, 创富港 置富广场 / 东方商务 / 新城广场 |
| 深港跨境 | 优客工场 中天元 (福田保税区), 创富港 现代商务 / 广银大厦, 富临大酒店, TEC 钻石塔, 阿里云, 前海梦工场, 深圳北站港澳青创 |
| 招人 / 科技园 · 西丽大学城 | WeWork TCL / 康佳 / 威新, TEC 春笋, 阿里云, BEEPLUS, 柴火, 创速工坊, 模力营 |
| 融资路演 / 客户接待 | 平安 IFC 85F, 地王, 中洲 SCC, 前海世茂 58F, 春笋, 深业上城, 天利中央, 创维海外 |
| 低成本 / 政策免租 | 模力营 (2 年), 南太云创谷 (12 个月+水电), 乐荟 (1–3 年), 康利城 (半年), 光引粒 (最高 3 年), 天使荟 (3 折), 创富港, Ucommune, Regus 创维/梧桐岛 |
| 景观 / 高层 | 平安 IFC 85F, 地王, 中洲 SCC, 前海世茂 58F, 春笋, 阿里云, 深业上城, 梧桐岛, 东部华侨城, 创维海外 |

## Data caveats (important)

- **Prices are public list / starting prices**, excl. tax, property fee, deposit. Regus lists ¥/person/day on a
  24-month basis; the app converts to monthly at ×21 days — short stays cost more. "询价" carries no number.
  OPC / incubator "policy" prices are modelled as ¥0 and only appear under the "政策/免租型" filter.
- **创富港 does not publish per-centre rent.** The app assigns district-level starting prices
  (福田/南山/罗湖 ¥800, 龙岗/宝安/龙华/盐田 ¥500; brand reference ¥500 起 / 1-person room ¥1,080 起 / day desk ¥50 起)
  and flags them 「估」. Confirm by phone before ordering.
- **Ucommune prices are third-party directory prices** (kbgok), not live official rates.
- **Coordinates**: 创富港's 128 centres come from its official site in Baidu BD09, converted to WGS84
  (±100–200 m). Two obvious source errors were corrected (佳和大厦 21F was placed in 车公庙; 光大银行大厦 had
  lat/lng 0,0). The other 84 entries were checked against OSM building names via Nominatim/Overpass;
  9 remain street-level and 9 park-level approximations (badge 「坐标估」).
- **Metro**: OSM subway entrances in Shenzhen (1,594 usable of 1,613 nodes, 396 station records / 353 names). Each space tries its
  2 nearest distinct exits and picks the shorter OSRM `routed-foot` route — 178 routed, 33 estimated (park-level
  coordinates or detour >2.6× straight) as straight ×1.3, flagged 「≈ … m（估）」. Walking distance is set to at
  least the straight-line distance (OSRM snapping artefacts).
- **Malls / restaurants** are OpenStreetMap counts — `shop=mall|department_store` (528 citywide) and
  `amenity=restaurant|cafe|fast_food` (4,058 in the bbox). They are lower bounds; basement arcades, food courts
  and delivery kitchens are missing.
- **Driving** uses OSRM free-flow times (no congestion), to T3 for the airport and to the nearest of 7 factory
  anchors (坂田华为, 富士康龙华, 宝安福永·沙井, 龙华观澜·大浪, 坪山比亚迪, 东莞长安, 东莞松山湖) and 4 ports
  (福田, 深圳湾, 罗湖口岸, 蛇口邮轮中心). "🏭 label" is the nearest anchor, so it can be 10–30 km away.
- **Views** are graded from building/height/position descriptions: ★★★ landmark towers (9), ★★ explicit
  high-floor / sea-view description (29), ★ potential only (64, including 34 创富港 high-floor flags in ordinary towers).
  Not a guarantee — orientation, blockage and the actual unit matter.
- **OPC / policy listings change quickly** (2025–2026 listings, some still under construction, e.g. 复兴世纪大厦).
  Eligibility requires company registration / approval. Several OPC coordinates are district-level.
- **Coverage**: chain brands, OPC communities and maker spaces with public pages only; small local operators are
  not exhausted (industry counts >200 coworking projects in Shenzhen, 2025-05).

## Files

| file | purpose |
|---|---|
| `index.html` | the whole app (inline CSS/JS, data inlined, Leaflet from unpkg) |
| `data/spaces.json` | 211 curated spaces: brand, address, coords, floor, price, view, tags, source |
| `data/osm_metrics.json` | per-space metro / mall / food / driving metrics (join key = space id) |
| `data/i18n_en.json` | English text for every data string, keyed by bucket (name / addr / note / view_note / price_text / tag / station / mall / src_name) |
| `tools/i18n_overrides.json` | hand-written English for metro stations (pinyin), keyed tags/view notes/malls/names, and fixes for machine-translation slips |
| `raw/translate_cache.json` | MyMemory translation cache (zh→en) |
| `raw/chuangfugang.json` | 128 scraped 创富港 centres (BD09 coords, metro hint, tags) |
| `raw/curated_spaces.json` | 84 hand-curated non-创富港 spaces with notes and sources |
| `raw/geocode_cache.json` | Nominatim cache |
| `raw/osm_*.json` | cached Overpass results: subway stations/entrances/lines, malls, food, district boundaries |
| `tools/scrape_chuangfugang.py` | scrape 创富港 Shenzhen centre list |
| `tools/geocode.py` | Nominatim geocoding (bounded to Shenzhen, cached) |
| `tools/build_dataset.py` | BD09→WGS84, district polygons, view grading, merge → `data/spaces.json` |
| `tools/refresh_osm.py` | Subway entrances, malls, food, OSRM foot/driving matrices → `data/osm_metrics.json` |
| `tools/translate_dataset.py` | machine-translate every data string (MyMemory free API, cached, parallel) + apply `i18n_overrides.json` → `data/i18n_en.json` |
| `tools/index.template.html` | page template with data placeholders (zh + en UI blocks, guide, brand panels, `applyLang()`) |
| `tools/build_html.py` | inline spaces + metrics + i18n JSON into `index.html` |
| `.nojekyll` | lets GitHub Pages serve the folder as-is |

## Rebuild

```bash
python3 tools/scrape_chuangfugang.py   # optional: refresh 创富港 list  -> raw/chuangfugang.json
python3 tools/geocode.py               # optional: geocode new entries -> raw/geocode_cache.json
python3 tools/build_dataset.py         # -> data/spaces.json
python3 tools/refresh_osm.py           # -> data/osm_metrics.json (Overpass + OSRM; cached in raw/)
python3 tools/build_dataset.py && python3 tools/translate_dataset.py
                                       # -> data/i18n_en.json (MyMemory, cached; only new strings hit the API)
python3 tools/build_html.py            # -> index.html (inlines spaces + metrics + i18n)
```

`refresh_osm.py` caches every Overpass/OSRM response under `raw/`, so re-runs only fetch new points.
Note: `router.project-osrm.org/.../foot` ignores the profile and returns driving speeds; the script uses
`routing.openstreetmap.de/routed-foot` for walking and `router.project-osrm.org` driving table for cars.

## Bilingual notes

- The **EN / 中文** toggle lives in the page header; the state is stored in `localStorage.szcw_lang`
  and survives reloads. `file://` works the same as hosting.
- English data text is produced by `tools/translate_dataset.py` using the free MyMemory API
  (`zh-CN|en`), cached in `raw/translate_cache.json` so re-runs only translate new strings.
  Machine output is then post-processed: global term fixes (e.g. URWORK → Ucommune, Shum Yip,
  Chegongmiao, Futian Bonded Zone), **hand-written metro station names** (pinyin / official English:
  Nanyou West, Hi-Tech Park, Universiade, Mission Hills …), and ~370 hand-written overrides for tags,
  view notes, mall names, addresses and source labels in `tools/i18n_overrides.json`.
- Chinese source fields stay in the dataset; English fields are attached at runtime (`s._en`), and
  search matches both languages at once. Filter/sort values remain the stable ids (brand, district,
  line, budget codes), so switching language never loses the current filter state.
- Map popups, card text, SVG-fallback labels and the visible search box all follow the selected
  language; the only Chinese characters visible in EN mode are the toggle button label “中文”.

## Method / accuracy pass (reproducible)

1. **创富港** — 128 centres from `bzsns.com.cn` (16 pages × 8), BD09 → GCJ02 → WGS84; one test row removed.
2. **Other 84** — brand sites, government releases and channel pages; addresses resolved with Nominatim + Overpass
   building lookups, then hand-fixed (e.g. 天利中央广场, 春笋/华润大厦, 深圳湾钻石塔 = 喜之郎大厦, 嘉里建设广场,
   前海世茂 = 世茂前海中心, 泰华梧桐中心, 复兴世纪大厦, 国际机器人产业园 …).
3. **Districts** — OSM `admin_level=6` boundaries; split boundary ways stitched into rings for point-in-polygon.
4. **Subway** — 396 station records (353 names), 1,613 entrances (`railway=subway_entrance`, 1,594 matched), entrance→station ≤550 m, exit from `ref`,
   lines from `route=subway` relations (2/8 merged on shared track).
5. **Walk** — 2 nearest distinct exits per space, OSRM `routed-foot` table (batches of 40), fallback single route.
   Tier: 1 ≤350 m, 2 ≤550 m, 3 >550 m, 4 estimated.
6. **Malls / food** — nearest `shop=mall|department_store`, count within 1 km; food counts within 500 m / 800 m.
7. **Driving** — OSRM `table/v1/driving` (batches of 80) to 13 anchors.

Selected corrections found by the pass:

| item | first guess | verified |
|---|---|---|
| 佳和大厦 21F (创富港) | 车公庙 (wrong in source) | 华强北 22.5438,114.0802, same building as 15F/32484 |
| 光大银行大厦 | lat/lng 0,0 | ~22.5375,114.0105 (approx) |
| 天安云谷 OPC | 岗头 ~300 m | 岗头 C2, routed 778 m (OPC block is across the road) |
| 柴火创客空间 | — | 石鼓 C, 79 m (snapping had returned 38 m < straight) |
| 前海世茂 58F | 前海 generic | 世茂前海中心, 鲤鱼门 A, 268 m |
| 深圳湾钻石塔 (TEC) | 后海 generic | 喜之郎大厦, 后海/南山, 1.9 km to 深圳湾口岸 |
| 优客工场 阿里云大厦 | 阿里云大厦 | 阿里中心, 后海 1.9 km to 深圳湾口岸 |

## Publish on GitHub Pages

```bash
git remote add origin git@github.com:<you>/<repo>.git
git push -u origin main
# repo → Settings → Pages → Source: Deploy from branch → main / (root)
```

## Sources

- 创富港: bzsns.com.cn/space/office_service/city_id/202.html (128 Shenzhen centres; brand price 500 元起, 1 人间 ¥1,080 起, 日租 50 元起)
- WeWork: wework.cn/zh-CN/city/shenzhen/ (5 buildings, fixed/dedicated desk prices)
- Regus: regus.cn/coworking-space/china/深圳, regus.cn/office-space/china/广东省/深圳市/... (22 centres, ¥/day list prices, 24-month basis)
- Spaces: spacesworks.com/zh/cn/601 (IWG sister brand, 3 centres)
- 德事 TEC: executivecentre.com/zh-hk/office-space/gem-tower/, tecoffices.com/shenzhen/gem.html, kbgok news 13757 (prices, deposit terms)
- Ucommune: youkegongchang.kbgok.com/s10 (17 Shenzhen locations + directory prices), kbgok news 13805 / 14321
- BEEPLUS: beeplus.com, bee.kbgok.com (G&G ¥800 起, 深业金融基地 ¥940 起)
- 柴火: chaihuo.org (¥1,500/month fixed desk, equipment)
- 深圳科创学院 创速工坊: innoxsz.com/explore-innox
- 华强北 OPC: szft.gov.cn post_12723873, post_12723768, post_12974715 (智方舟 prototyping), szft.gov.cn/hdjlpt/detail?pid=3366968 (复兴世纪 2,300 m² + ~10,000 m² OPC centre), sz.gov.cn post_12974715
- 坂田 OPC (星河WORLD / 天安云谷 / 乐荟 / 金荣达 / 国际机器人产业园): lg.gov.cn post_12743720, opc.baidu.com/cities
- 模力营: szns.gov.cn post_13082619 (云科技大厦 4–8F, 2 years free)
- 光明 OPC: szgm.gov.cn post_12763154 (南太云创谷 12 months, 光引粒 up to 3 years)
- 前海梦工场: qh.sz.gov.cn post_12221827, ehub.hk.cn/zh/join_us
- 坪山 AI 未来营: opc.baidu.com park-detail; 天使荟: sz.gov.cn post_12602690
- 市场/价格背景: workin.space/zh/china/shenzhen, kbgok news 15102 (Shenzhen >200 coworking projects, 2025-05)
- Geodata: © OpenStreetMap contributors (ODbL) via Overpass/Nominatim; routing © OSRM; map tiles © OpenStreetMap
