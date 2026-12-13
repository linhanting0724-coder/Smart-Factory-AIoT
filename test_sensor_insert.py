import sqlite3
from datetime import datetime, timezone
from pathlib import Path

# 取得資料庫的位置
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "factory.db"

# 準備一筆測試資料
machine_id = "M001"
temperature = 45.2
vibration = 0.25
current = 8.1
rpm = 1500
timestamp = datetime.now(timezone.utc).isoformat(
    timespec="seconds"
)

# 連接資料庫
with sqlite3.connect(DB_PATH) as conn:

    # 新增一筆感測資料
    cursor = conn.execute("""
        INSERT INTO sensor_data
        (machine_id, temperature, vibration, current, rpm, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        machine_id,
        temperature,
        vibration,
        current,
        rpm,
        timestamp
    ))

    # 確認寫入
    conn.commit()

    # 顯示新增資料的 ID
    print("新增資料 ID：", cursor.lastrowid)

print("感測資料已成功寫入 SQLite！")
print("資料庫位置：", DB_PATH)