#!/usr/bin/env python3
# Tägliche Umsätze TUIC DACH 9127, exkl. Payback (426667,469409), via Transactions-API.
# Output: .tuic_9127_daily_data.json  (enthält ABSOLUTE Tageswerte — bleibt lokal, NICHT auf GitHub)

import json, os, sys, time, urllib.request, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
CRED = os.path.join(BASE, ".awin-credentials")
OUT  = os.environ.get("DAILY_OUT", os.path.join(BASE, ".tuic_9127_daily_data.json"))
EXCLUDE = {426667, 469409}
ADV = 9127

# CI (GitHub Actions) liefert den Token als Umgebungsvariable (Secret).
# Lokal auf dem Mac wird weiterhin die .awin-credentials-Datei gelesen.
token = os.environ.get("AWIN_API_TOKEN")
if not token and os.path.exists(CRED):
    with open(CRED) as f:
        for line in f:
            line = line.strip()
            if line.startswith("AWIN_API_TOKEN"):
                token = line.split("=", 1)[1].strip().strip('"').strip("'")

if not token:
    print("NO_TOKEN"); sys.exit(1)

today = datetime.date.today()

def last_day(y, m):
    nxt = datetime.date(y+1,1,1) if m==12 else datetime.date(y, m+1, 1)
    return nxt - datetime.timedelta(days=1)

daily = {}   # 'YYYY-MM-DD' -> sale sum excl payback

def fetch_chunk(y, m):
    start = datetime.date(y, m, 1)
    end = last_day(y, m)
    if end > today: end = today
    if start > today: return
    url = (f"https://api.awin.com/advertisers/{ADV}/transactions/"
           f"?startDate={start:%Y-%m-%d}T00:00:00&endDate={end:%Y-%m-%d}T23:59:59"
           f"&dateType=transaction&timezone=Europe/Berlin")
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    # AWIN erlaubt max. 20 Requests/Minute; bei 429 einmal ~65s warten und erneut versuchen.
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                rows = json.load(r)
            break
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            print(f"HTTPError {e.code} for {y}-{m:02d}: {body}", file=sys.stderr)
            if e.code == 429 and attempt == 1:
                time.sleep(65)
                continue
            raise
    for t in rows:
        pid = int(t.get("publisherId", 0) or 0)
        if pid in EXCLUDE: continue
        # Whitelist statt Blacklist: AWIN kennt neben approved/pending/declined
        # auch z.B. "deleted" (gelöschte/fehlerhafte Buchungen) — die dürfen
        # genau wie declined NICHT mitgezählt werden. Nur approved+pending zählen.
        if (t.get("commissionStatus") or "").lower() not in ("approved", "pending"): continue
        td = t.get("transactionDate","")[:10]
        if not td: continue
        amt = (t.get("saleAmount") or {}).get("amount", 0) or 0
        daily[td] = daily.get(td, 0.0) + float(amt)

for y in range(2025, today.year + 1):
    for m in range(1, 13):
        if datetime.date(y, m, 1) > today: continue
        fetch_chunk(y, m)
        time.sleep(3.5)  # bleibt unter AWINs Limit von 20 Requests/Minute

daily = {k: round(v, 2) for k, v in sorted(daily.items())}
out = {"advertiser": ADV, "excluded": sorted(EXCLUDE),
       "generatedAt": datetime.datetime.now().isoformat(timespec="seconds"),
       "today": today.isoformat(), "daily": daily}
with open(OUT, "w") as f:
    json.dump(out, f, indent=0, ensure_ascii=False)

# Monatssummen zur Kontrolle
mon = {}
for k, v in daily.items():
    mon[k[:7]] = mon.get(k[:7], 0.0) + v
print("DAYS", len(daily))
print("MONTHS", json.dumps({k: round(v) for k, v in sorted(mon.items())}))
