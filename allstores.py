import pyodbc
import zipfile
import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

db_server = os.getenv('DB_SERVER')
db_database = os.getenv('DB_DATABASE')
db_username = os.getenv('DB_USERNAME')
db_password = os.getenv('DB_PASSWORD')

print(db_server, db_database, db_username)
#Proměnou měnit podle potřeby doplní se všude do názvů i do cesty
layout = "Jneradtest"
den = datetime.now().day
tmstmp = datetime.now().strftime("%Y%m%d%H%M%S")
den_str = str(den).zfill(2)


out_dir = Path(rf"\\pdrossmann\DATEN\vsichni\IT\guru\{layout}{tmstmp}")
out_dir.mkdir(parents=True, exist_ok=True)


conn = pyodbc.connect(
    f'DRIVER=ODBC Driver 17 for SQL Server;'
    f'SERVER={db_server};'
    f'DATABASE={db_database};'
    f'UID={db_username};'
    f'PWD={db_password}'
)

cursor = conn.cursor()
cursor.execute("""
    SELECT CAST(No_ AS INT)
    FROM [MiddlewareDB].[dbo].[LSC Store]
    WHERE TRY_CAST(No_ AS INT) IS NOT NULL
      AND TRY_CAST(No_ AS INT) < 400
""")
stores = [row[0] for row in cursor.fetchall()]

cursor.execute("select Label from [TestMiddlewareDB].[dbo].v_ItemAtributy_Labels")
csv_data = cursor.fetchall()

for store_no in stores:
    store_str = str(store_no).zfill(4)
    csv_path = out_dir / f"SL{store_str}-{layout}{den_str}.csv"
    zip_path = out_dir / f"HHTI{store_str}-{layout}{den_str}.zip"

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        for label_row in csv_data:
            label = label_row[0]
            f.write(f"{store_no},{label}\n")


    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(csv_path, arcname=csv_path.name)


    csv_path.unlink()
cursor.close()
conn.close()

print(f"Hotovo! Vytvořeno {len(stores)} ZIP souborů.")