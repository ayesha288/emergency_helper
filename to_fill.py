import sqlite3, csv
from search import DEMO_DISTRICTS

con = sqlite3.connect("emergency.db")
marks = ",".join("?" * len(DEMO_DISTRICTS))
rows = con.execute(
    f"SELECT district, name, address FROM hospital_list "
    f"WHERE lat IS NULL AND district IN ({marks}) ORDER BY district, name",
    DEMO_DISTRICTS).fetchall()
con.close()

with open("to_fill.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["district", "name", "address", "lat", "lon"])
    for r in rows:
        w.writerow([*r, "", ""])

print(f"{len(rows)} hospitals need coordinates. Saved in to_fill.csv")