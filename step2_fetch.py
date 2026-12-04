# step2_fetch.py
import requests, json, os, time

OVERPASS = "https://overpass-api.de/api/interpreter"

HEADERS = {
    "User-Agent": "EmergencyHelperStudentProject/1.0 (college competition prototype)",
    "Accept": "application/json",
}

CATEGORIES = {
    "hospital": ("amenity", "hospital"),
    "fire":     ("amenity", "fire_station"),
}

os.makedirs("raw", exist_ok=True)
districts = json.load(open("districts.json", encoding="utf-8"))

def fetch(rel_id, key, val, tries=4):
    area_id = 3600000000 + rel_id      # OSM's rule to turn a relation id into an area id
    q = (f'[out:json][timeout:180];area(id:{area_id})->.a;'
         f'nwr["{key}"="{val}"](area.a);out center tags;')
    for attempt in range(1, tries + 1):
        try:
            r = requests.post(OVERPASS, data={"data": q}, headers=HEADERS, timeout=200)
            if r.status_code == 200:
                return r.json()["elements"]
            print(f"   status {r.status_code}, waiting before retry {attempt}")
        except requests.RequestException as e:
            print(f"   error: {e}")
        time.sleep(15 * attempt)       # wait longer after each failure
    return None

failed = []
for i, d in enumerate(districts, start=1):
    for kind, (key, val) in CATEGORIES.items():
        safe_name = d["name"].replace(" ", "_")
        path = f"raw/{safe_name}__{kind}.json"
        if os.path.exists(path):       # already downloaded, skip
            continue
        print(f"[{i}/{len(districts)}] Fetching {kind} for {d['name']} ...")
        data = fetch(d["rel_id"], key, val)
        if data is None:
            print(f"   FAILED: {d['name']} {kind}")
            failed.append((d["name"], kind))
            continue
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        print(f"   saved {len(data)} {kind}")
        time.sleep(5)                  # be polite to the free server

print("\nDone.")
if failed:
    print("These failed, run the script again to retry them:")
    for f in failed:
        print("  ", f)