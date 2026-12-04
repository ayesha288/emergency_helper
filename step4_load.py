# step4_load.py
import json, glob, os, sqlite3

con = sqlite3.connect("emergency.db")
con.execute("""
CREATE TABLE IF NOT EXISTS services (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT NOT NULL,
    type     TEXT NOT NULL CHECK (type IN ('hospital','fire','police','garage')),
    district TEXT,
    lat      REAL NOT NULL,
    lon      REAL NOT NULL,
    phone    TEXT,
    address  TEXT
)""")
con.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_unique ON services(name, lat, lon)")
con.execute("CREATE INDEX IF NOT EXISTS idx_type ON services(type)")

total = 0
for path in glob.glob("raw/*.json"):
    base = os.path.basename(path)[:-5]
    district, kind = base.split("__")
    district = district.replace("_", " ")
    district = district.replace(" District", "").strip()
    if district == "Gondiya":
        district = "Gondia"
    for e in json.load(open(path, encoding="utf-8")):
        tags = e.get("tags", {})
        lat = e.get("lat") or e.get("center", {}).get("lat")
        lon = e.get("lon") or e.get("center", {}).get("lon")
        if lat is None or lon is None:
            continue
        name = tags.get("name:en") or tags.get("name") or f"Unnamed {kind}"
        phone = tags.get("phone") or tags.get("contact:phone") or ""
        address = tags.get("addr:full") or ", ".join(
            tags[k] for k in ("addr:housenumber", "addr:street", "addr:city") if k in tags)
        con.execute(
            "INSERT OR IGNORE INTO services (name,type,district,lat,lon,phone,address) VALUES (?,?,?,?,?,?,?)",
            (name, kind, district, lat, lon, phone, address))
        total += 1

con.commit()
print("Entries read from files:", total)
print("Rows now in services table:", con.execute("SELECT COUNT(*) FROM services").fetchone()[0])
for row in con.execute("SELECT type, COUNT(*) FROM services GROUP BY type"):
    print("  ", row)
con.close()