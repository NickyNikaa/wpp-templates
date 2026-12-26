#!/usr/bin/env python3
# Ersetzt in beiden YoY-Tools ausschließlich den const-DATA-Block. Alles andere bleibt unangetastet.
import json, re, os

BASE = os.environ.get("WPP_BASE", "/Users/nicoleemrich/Documents/Claude/Projects/WPP Media")
html_path = os.environ.get("HTML_PATH", os.path.join(BASE, "tuic-9127-yoy-tool.html"))
data_path = os.environ.get("ABS_DATA", os.path.join(BASE, "tuic_9127_abs_data.json"))
pattern = re.compile(r"const DATA\s*=\s*\{.*?\};(?=\s*\nconst MONTHS)", re.DOTALL)

def bake(html_path, data_path):
    with open(data_path) as f:
        data = json.load(f)
    with open(html_path) as f:
        html = f.read()
    block = "const DATA = " + json.dumps(data, ensure_ascii=False, separators=(", ", ": ")) + ";"
    html2, n = pattern.subn(lambda m: block, html)
    if n != 1:
        raise SystemExit(f"ERROR: expected 1 DATA replacement in {html_path}, got {n}")
    with open(html_path, "w") as f:
        f.write(html2)
    print(f"OK {os.path.basename(html_path)}, today={data['meta']['today']}")

bake(html_path, data_path)
h27, d27 = html_path.replace(".html", "-2027.html"), data_path.replace(".json", "_2027.json")
if os.path.exists(h27) and os.path.exists(d27):
    bake(h27, d27)
