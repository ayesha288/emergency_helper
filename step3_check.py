# step3_check.py
import json, glob, os

rows = {}
for path in glob.glob("raw/*.json"):
    name, kind = os.path.basename(path)[:-5].split("__")
    data = json.load(open(path, encoding="utf-8"))
    with_phone = sum(1 for e in data
                     if e.get("tags", {}).get("phone") or e.get("tags", {}).get("contact:phone"))
    with_name = sum(1 for e in data if e.get("tags", {}).get("name"))
    rows.setdefault(name, {})[kind] = (len(data), with_phone, with_name)

print(f"{'District':28} {'Hosp':>5} {'phone':>6} | {'Fire':>5} {'phone':>6}")
print("-" * 58)
tot = {"hospital": [0, 0], "fire": [0, 0]}
zero_fire = []
for name in sorted(rows):
    h = rows[name].get("hospital", (0, 0, 0))
    f = rows[name].get("fire", (0, 0, 0))
    print(f"{name.replace('_', ' '):28} {h[0]:>5} {h[1]:>6} | {f[0]:>5} {f[1]:>6}")
    tot["hospital"][0] += h[0]; tot["hospital"][1] += h[1]
    tot["fire"][0] += f[0];     tot["fire"][1] += f[1]
    if f[0] == 0:
        zero_fire.append(name.replace("_", " "))

print("-" * 58)
print(f"{'TOTAL':28} {tot['hospital'][0]:>5} {tot['hospital'][1]:>6} | {tot['fire'][0]:>5} {tot['fire'][1]:>6}")
print("\nFiles checked:", len(glob.glob('raw/*.json')), "(expected 72)")
print("Districts with ZERO fire stations:", zero_fire if zero_fire else "none")