import pathlib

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

#Proměnou měnit podle potřeby doplní se všude do názvů i do cesty
layout = "MID"
den = datetime.now().day
tmstmp = datetime.now().strftime("%Y%m%d%H%M%S")
den_str = str(den).zfill(2)

#Zde měnit složku, kam se budou ukládat výsledné ZIP soubory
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
    SELECT
    [Store],
    CAST([Store] AS varchar(10)) + ',' + [Label] AS Label
FROM [TestMiddlewareDB].[dbo].[v_ItemAtributy_Labels_MIA]
""")

files = {}

for Store, data in cursor:
    store_str = str(Store).zfill(4)
    csv_path = out_dir / f"SL{store_str}-{layout}{den_str}.csv"

    if Store not in files:
        files[Store] = csv_path.open("w", encoding="utf-8", newline="")

    files[Store].write(data + "\n")


for Store, f in files.items():
    f.close()

    store_str = str(Store).zfill(4)
    csv_path = out_dir / f"SL{store_str}-{layout}{den_str}.csv"
    zip_path = out_dir / f"HHTI{store_str}-{layout}{den_str}.zip"

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(csv_path, arcname=csv_path.name)

    csv_path.unlink()