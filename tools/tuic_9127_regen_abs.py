#!/usr/bin/env python3
# Baut die Daten für beide YoY-Tools aus den Tageswerten:
#   tuic_9127_abs_data.json       -> tuic-9127-yoy-tool.html       (2025 vs. 2026, endet am 31.12.2026)
#   tuic_9127_abs_data_2027.json  -> tuic-9127-yoy-tool-2027.html  (2026 vs. 2027)
import json, os

BASE = os.environ.get("WPP_BASE", "/Users/nicoleemrich/Documents/Claude/Projects/WPP Media")
src = os.environ.get("DAILY_SRC", os.path.join(BASE, ".tuic_9127_daily_data.json"))
dst = os.environ.get("ABS_DST", os.path.join(BASE, "tuic_9127_abs_data.json"))

# Jahresziele exkl. Payback. 2026: am 21.12.2026 von TUI Cruises um 5 % gesenkt (vorher 30,7 Mio €).
# 2027: vorläufig 30,7 Mio €, bis TUI Cruises das neue Ziel nennt.
TARGETS = {"2025": 24500000, "2026": 29165000, "2027": 30700000}

with open(src) as f:
    raw = json.load(f)
today = raw["today"]
jahre = {}
for date, val in raw["daily"].items():
    jahre.setdefault(date[:4], {})[date[5:]] = val

def meta(stichtag):
    return {"label": "Mein Schiff DACH 9127", "today": stichtag,
            "generatedAt": raw.get("generatedAt", today),
            "note": "Absolute €-Tageswerte, exkl. Payback (426667+469409), netto (Stornos raus)"}

out = {
    "meta": meta(min(today, "2026-12-31")),
    "targets": {y: TARGETS[y] for y in ("2025", "2026")},
    "corr": {"amount": 1128000, "from": "2026-04-20", "full_by": "2026-05-31",
             "note": "Cashback/Voucher-Cluster (Standardlink-Defekt ab 20.04.2026)"},
    "d2025": jahre.get("2025", {}), "d2026": jahre.get("2026", {}),
}
out27 = {"meta": meta(today), "targets": {y: TARGETS[y] for y in ("2026", "2027")},
         "d2026": jahre.get("2026", {}), "d2027": jahre.get("2027", {})}

for path, o in ((dst, out), (dst.replace(".json", "_2027.json"), out27)):
    with open(path, "w") as f:
        json.dump(o, f, ensure_ascii=False, separators=(", ", ": "))
print(json.dumps(out, ensure_ascii=False, separators=(", ", ": ")))
