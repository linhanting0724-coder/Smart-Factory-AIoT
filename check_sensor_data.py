import sqlite3
from pathlib import Path

# 找到資料庫位置
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "factory.db"

# 確認資料庫存在
if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

# 連接資料庫
with sqlite3.connect(DB_PATH) as conn:

    cursor = conn.execute("""
        SELECT
            id,
            machine_id,
            temperature,
            vibration,
            current,
            rpm,
            timestamp
        FROM sensor_data
        ORDER BY id DESC
        LIMIT 5
    """)

    rows = cursor.fetchall()

# 顯示查詢結果
print("===== 智慧工廠感測資料查詢 =====")

for row in rows:
    print("------------------------------")
    print(f"資料 ID：{row[0]}")
    print(f"機台：{row[1]}")
    print(f"溫度：{row[2]} °C")
    print(f"震動：{row[3]} mm/s")
    print(f"電流：{row[4]} A")
    print(f"轉速：{row[5]} RPM")
    print(f"時間：{row[6]}")

print(f"\n共查詢到 {len(rows)} 筆資料")
print("===== 查詢完成 =====")