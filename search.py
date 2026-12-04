# search.py
DEMO_DISTRICTS = ["Pune", "Thane", "Raigad", "Nagpur", "Nashik",
                  "Chhatrapati Sambhajinagar", "Palghar", "Ahilyanagar",
                  "Buldhana", "Sangli"]
import sqlite3, math

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))

def nearest(lat, lon, kind, limit=3, db="emergency.db"):
    con = sqlite3.connect(db)
    rows = con.execute(
        "SELECT name, lat, lon, phone, address FROM services WHERE type = ?",
        (kind,)).fetchall()
    con.close()
    results = []
    for name, la, lo, phone, address in rows:
        results.append({
            "name": name,
            "km": round(haversine_km(lat, lon, la, lo), 2),
            "phone": phone or "no number listed",
            "address": address or "",
            "lat": la,
            "lon": lo,
        })
    return sorted(results, key=lambda r: r["km"])[:limit]

def districts(db="emergency.db"):
    con = sqlite3.connect(db)
    found = {r[0] for r in con.execute(
        "SELECT DISTINCT district FROM services WHERE district IS NOT NULL")}
    con.close()
    return [d for d in DEMO_DISTRICTS if d in found]

def landmarks(district, db="emergency.db"):
    con = sqlite3.connect(db)
    rows = con.execute(
        "SELECT name, lat, lon FROM services WHERE district = ? AND name NOT LIKE 'Unnamed%' ORDER BY name",
        (district,)).fetchall()
    con.close()
    return rows

def listed_hospitals(district, lat, lon, db="emergency.db"):
    con = sqlite3.connect(db)
    rows = con.execute(
        "SELECT name, address, phone, lat, lon FROM hospital_list WHERE district = ?",
        (district,)).fetchall()
    con.close()
    results = []
    for name, address, phone, la, lo in rows:
        km = round(haversine_km(lat, lon, la, lo), 2) if la is not None else None
        results.append((name, address, phone, km))
    # hospitals with a known distance first (closest first), the rest after, by name
    return sorted(results, key=lambda r: (r[3] is None, r[3] or 0, r[0]))

if __name__ == "__main__":
    for kind in ["hospital", "fire"]:
        print(f"\nNearest {kind}:")
        for r in nearest(19.0771, 72.9986, kind):
            print(f"  {r['name']} - {r['km']} km - {r['phone']}")