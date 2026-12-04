import sqlite3
con = sqlite3.connect("emergency.db")

print("Excel hospitals with coordinates:",
      con.execute("SELECT COUNT(*) FROM hospital_list WHERE lat IS NOT NULL").fetchone()[0],
      "of",
      con.execute("SELECT COUNT(*) FROM hospital_list").fetchone()[0])

print("\nOSM hospitals in Pune with 'alandi' or 'chakan' in the name:")
for r in con.execute("""SELECT name, lat, lon FROM services
                        WHERE type='hospital' AND district='Pune'
                        AND (LOWER(name) LIKE '%alandi%' OR LOWER(name) LIKE '%chakan%')"""):
    print("  ", r)