"""Regression tests for the three Critical findings from the 2026-12-27 review.

Each test drives the real code path (the actual parse_floor / postfix functions and
the sortList comparator shipped in index.html) so it goes red if the fix is reverted.

Run:  python3 -m pytest tests/ -q
"""
import importlib.util
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))


def _load(mod_name, filename):
    spec = importlib.util.spec_from_file_location(mod_name, ROOT / "tools" / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- R1-3: parse_floor must not turn room/unit numbers into floors ----

def test_parse_floor_rejects_room_numbers():
    bd = _load("bd", "build_dataset.py")
    assert bd.parse_floor("创新科技广场一期A座(1201)") == ""
    assert bd.parse_floor("创新科技广场二期东座(405)") == ""
    assert bd.parse_floor("1983创意小镇A1栋(107)") == ""
    assert bd.parse_floor("某大厦(3栋)") == ""  # building number alone is not a floor


def test_parse_floor_keeps_and_expands_real_floors():
    bd = _load("bd", "build_dataset.py")
    assert bd.parse_floor("天祥大厦C座(13楼)") == "13F"
    assert bd.parse_floor("新城市花园1栋(2层)") == "2F"
    assert bd.parse_floor("1983创意小镇A1栋(2、3、4楼)") == "2/3/4F"
    assert bd.parse_floor("海运中心(13、14楼)") == "13/14F"
    assert bd.parse_floor("山灵数码(1-3楼)") == "1-3F"
    assert bd.parse_floor("新城广场大厦一栋(3楼A区)") == "3F"
    assert bd.parse_floor("花样年美年国际广场(5栋5楼)") == "5F"
    assert bd.parse_floor("天祥大厦B座(9B1)") == "9F"
    assert bd.parse_floor("某大厦（12楼）") == "12F"  # fullwidth parens
    assert bd.parse_floor("某大厦(12F)") == "12F"
    assert bd.parse_floor("无括号大厦") == ""


def test_shipped_spaces_have_no_room_number_floors():
    spaces = json.loads((ROOT / "data" / "spaces.json").read_text(encoding="utf-8"))["spaces"]
    by_id = {s["id"]: s for s in spaces}
    for sid in ("cf74290", "cf74299", "cf74777"):
        assert by_id[sid]["floor"] == "", sid
    assert by_id["cf74091"]["floor"] == "2/3/4F"
    # the three room-number names must carry no floor badge
    for sid in ("cf74290", "cf74299", "cf74777"):
        assert "F" not in by_id[sid]["floor"], sid


# ---- R1-2: translation postfix must be idempotent; shipped name repaired ----

def test_postfix_idempotent_for_angel_club():
    td = _load("td", "translate_dataset.py")
    for inp in ("Angel Club", "Tianshihui Angel Club",
                "Tianshihui Tianshihui Tianshihui Angel Club"):
        out = td.postfix(inp, "name", "天使荟")
        assert out == "Tianshihui Angel Club"
        assert td.postfix(out, "name", "天使荟") == out


def test_subs_guard_does_not_accumulate():
    td = _load("td", "translate_dataset.py")
    td.SUBS.append(("Foo Club", "Prefix Foo Club"))  # output contains input
    try:
        s = "Foo Club"
        for _ in range(5):
            s = td.postfix(s)
        assert s == "Prefix Foo Club"
    finally:
        td.SUBS.pop()


def test_shipped_angel_club_name_repaired():
    en = json.loads((ROOT / "data" / "i18n_en.json").read_text(encoding="utf-8"))
    v = en["name"]["天使荟"]
    assert v == "Tianshihui Angel Club"
    assert v.count("Tianshihui") == 1


# ---- R1-1: ¥0 policy spaces must sort first in rent low→high (drive shipped JS) ----

def _run_shipped_sort(items, sort_key):
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    m = re.search(r"function sortList\(list\)\{.*?\n\}", html, re.DOTALL)
    assert m, "sortList not found in index.html"
    script = (
        f"const state={{sort:{json.dumps(sort_key)}}};\n"
        + m.group(0)
        + f"\nconst list={json.dumps(items)};\n"
        + "sortList(list);\nconsole.log(JSON.stringify(list));\n"
    )
    r = subprocess.run(["node", "-e", script], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout.strip())


def test_price_sort_puts_zero_policy_first():
    items = [
        {"id": "paid", "perMonth": 400, "est": False},
        {"id": "free", "perMonth": 0, "est": False},
        {"id": "ask", "perMonth": None, "est": False},
    ]
    out = _run_shipped_sort(items, "price")
    assert [x["id"] for x in out] == ["free", "paid", "ask"]
    assert out[0]["perMonth"] == 0


def test_price_sort_all_zero_policy_before_paid():
    items = [{"id": f"p{i}", "perMonth": v, "est": False}
             for i, v in enumerate([2742, 0, 0, 800, 0, 500])]
    out = _run_shipped_sort(items, "price")
    months = [x["perMonth"] for x in out]
    assert months == sorted(months, key=lambda v: 1e9 if v is None else v)
    assert months[:3] == [0, 0, 0]