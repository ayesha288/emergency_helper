# load_excel.py
import sqlite3
import pandas as pd

XLSX = "hospitals.xlsx"

FIX = {"bhid": "Beed", "chhtrapati shambhajinagar": "Chhatrapati Sambhajinagar"}

def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None

sheets = pd.read_excel(XLSX, sheet_name=None, dtype=str)

con = sqlite3.connect("emergency.db")
con.execute("""
CREATE TABLE IF NOT EXISTS hospital_list (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT NOT NULL,
    district TEXT NOT NULL,
    address  TEXT,
    phone    TEXT,
    lat      REAL,
    lon      REAL,
    UNIQUE (name, district)
)""")
con.execute("DELETE FROM hospital_list")    # clean reload, so re-running never doubles the data

count = 0
for sheet, df in sheets.items():
    df.columns = [str(c).strip().upper() for c in df.columns]
    if "NAME" not in df.columns:
        print("Skipped sheet (no NAME column):", sheet)
        continue
    district = FIX.get(sheet.strip().lower(), sheet.strip().title())
    for _, r in df.iterrows():
        if pd.isna(r["NAME"]):
            continue
        name = " ".join(str(r["NAME"]).split())
        addr = " ".join(str(r["ADDRESS"]).split()) if pd.notna(r.get("ADDRESS")) else None
        phone = str(r["CONTACT NO."]).strip() if pd.notna(r.get("CONTACT NO.")) else None
        lat = num(r.get("LATITUDE"))
        lon = num(r.get("LONGITUDE"))
        con.execute(
            "INSERT OR IGNORE INTO hospital_list (name, district, address, phone, lat, lon) VALUES (?,?,?,?,?,?)",
            (name, district, addr, phone, lat, lon))
        count += 1

con.commit()
print("Entries read from Excel:", count)
print("Rows in hospital_list:", con.execute("SELECT COUNT(*) FROM hospital_list").fetchone()[0])
print("With phone:", con.execute("SELECT COUNT(*) FROM hospital_list WHERE phone IS NOT NULL AND phone != ''").fetchone()[0])
print("With address:", con.execute("SELECT COUNT(*) FROM hospital_list WHERE address IS NOT NULL AND address != ''").fetchone()[0])
print("With coordinates:", con.execute("SELECT COUNT(*) FROM hospital_list WHERE lat IS NOT NULL").fetchone()[0])
print("\nHospitals per district:")
for row in con.execute("SELECT district, COUNT(*) FROM hospital_list GROUP BY district ORDER BY district"):
    print("  ", row)
con.close()