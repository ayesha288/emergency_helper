# match_coords.py
import sqlite3, csv, re
from difflib import SequenceMatcher

THRESHOLD = 0.75
# words that carry no identity: they appear in almost every hospital name
NOISE = {"hospital", "hospitals", "dist", "district", "rural", "sub", "civil",
         "general", "govt", "government", "centre", "center", "dh", "rh",
         "sdh", "gh", "chc", "phc", "the", "of"}

def clean(name):
    name = re.sub(r"[^a-z0-9 ]", " ", (name or "").lower())
    return " ".join(w for w in name.split() if w not in NOISE)

con = sqlite3.connect("emergency.db")

# OSM hospitals grouped by district
osm = {}
for name, lat, lon, district in con.execute(
        "SELECT name, lat, lon, district FROM services "
        "WHERE type = 'hospital' AND name NOT LIKE 'Unnamed%'"):
    osm.setdefault(district, []).append((name, lat, lon, clean(name)))

# warn if district spellings differ between the two tables
missing = {d for (d,) in con.execute("SELECT DISTINCT district FROM hospital_list")} - set(osm)
if missing:
    print("Districts in Excel list but not in OSM data:", sorted(missing))

matched, unsure = 0, []
rows = con.execute("SELECT rowid, name, district FROM hospital_list").fetchall()
for rowid, name, district in rows:
    best_score, best = 0, None
    for o_name, lat, lon, o_clean in osm.get(district, []):
        score = SequenceMatcher(None, clean(name), o_clean).ratio()
        if score > best_score:
            best_score, best = score, (o_name, lat, lon)
    if best and best_score >= THRESHOLD:
        con.execute("UPDATE hospital_list SET lat = ?, lon = ? WHERE rowid = ?",
                    (best[1], best[2], rowid))
        matched += 1
    else:
        unsure.append((district, name, best[0] if best else "", round(best_score, 2)))

con.commit()
con.close()

with open("needs_check.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["district", "excel_name", "best_osm_guess", "score"])
    w.writerows(unsure)

print(f"Matched: {matched} of {len(rows)}")
print(f"Needs manual check: {len(unsure)} (saved in needs_check.csv)")
print("\nSample of unsure ones:")
for u in unsure[:10]:
    print("  ", u)