# step1_districts.py
import requests, json

OVERPASS = "https://overpass-api.de/api/interpreter"

HEADERS = {
    "User-Agent": "EmergencyHelperStudentProject/1.0 (college competition prototype)",
    "Accept": "application/json",
}

query = """
[out:json][timeout:120];
area["name"="Maharashtra"]["admin_level"="4"]->.state;
rel["boundary"="administrative"]["admin_level"="5"](area.state);
out tags;
"""

r = requests.post(OVERPASS, data={"data": query}, headers=HEADERS, timeout=180)
print("Status:", r.status_code)
r.raise_for_status()

districts = []
for e in r.json()["elements"]:
    name = e["tags"].get("name:en") or e["tags"].get("name")
    districts.append({"rel_id": e["id"], "name": name})
districts.sort(key=lambda d: d["name"])

print("Districts found:", len(districts))
for d in districts:
    print(d)

with open("districts.json", "w", encoding="utf-8") as f:
    json.dump(districts, f, indent=2, ensure_ascii=False)