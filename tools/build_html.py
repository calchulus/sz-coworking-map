#!/usr/bin/env python3
"""Inline data/spaces.json + data/osm_metrics.json + data/i18n_en.json into index.html (single self-contained file)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
tpl = (ROOT / "tools" / "index.template.html").read_text(encoding="utf-8")
spaces = json.loads((ROOT / "data" / "spaces.json").read_text(encoding="utf-8"))["spaces"]
metrics = json.loads((ROOT / "data" / "osm_metrics.json").read_text(encoding="utf-8"))

# keep only metrics for spaces we ship
metrics = {s["id"]: metrics[s["id"]] for s in spaces if s["id"] in metrics}

en_path = ROOT / "data" / "i18n_en.json"
i18n = json.loads(en_path.read_text(encoding="utf-8")) if en_path.exists() else {}

def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

html = (tpl.replace("/*__SPACES__*/[]", js(spaces))
           .replace("/*__METRICS__*/{}", js(metrics))
           .replace("/*__I18N__*/{}", js(i18n)))
out = ROOT / "index.html"
out.write_text(html, encoding="utf-8")
print("wrote", out, len(html), "bytes;", len(spaces), "spaces;", len(metrics), "metrics;", sum(len(v) for v in i18n.values()), "i18n strings")
