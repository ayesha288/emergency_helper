import sqlite3
con = sqlite3.connect("emergency.db")

districts = [r[0] for r in con.execute(
    "SELECT DISTINCT district FROM services WHERE district IS NOT NULL")]

rows = []
for d in districts:
    osm_h = con.execute("SELECT COUNT(*) FROM services WHERE district=? AND type='hospital'", (d,)).fetchone()[0]
    fire = con.execute("SELECT COUNT(*) FROM services WHERE district=? AND type='fire'", (d,)).fetchone()[0]
    xl = con.execute("SELECT COUNT(*) FROM hospital_list WHERE district=?", (d,)).fetchone()[0]
    xl_c = con.execute("SELECT COUNT(*) FROM hospital_list WHERE district=? AND lat IS NOT NULL", (d,)).fetchone()[0]
    rows.append((d, fire, osm_h, xl, xl_c))

rows.sort(key=lambda r: (-r[1], -r[4]))
print(f"{'district':28} {'fire':>5} {'osm_hosp':>9} {'excel':>6} {'excel+coords':>13}")
for r in rows:
    print(f"{r[0]:28} {r[1]:>5} {r[2]:>9} {r[3]:>6} {r[4]:>13}")