import sqlite3
from pathlib import Path

# 資料庫位置
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "factory.db"

if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

print("===== 智慧工廠資料庫升級 =====")

with sqlite3.connect(DB_PATH) as conn:

    # 查詢目前資料表的欄位
    cursor = conn.execute(
        "PRAGMA table_info(sensor_data)"
    )

    existing_columns = [
        row[1] for row in cursor.fetchall()
    ]

    # 新增 status
    if "status" not in existing_columns:
        conn.execute("""
            ALTER TABLE sensor_data
            ADD COLUMN status TEXT
        """)
        print("status 新增成功")
    else:
        print("status 已存在")

    # 新增 round_number
    if "round_number" not in existing_columns:
        conn.execute("""
            ALTER TABLE sensor_data
            ADD COLUMN round_number INTEGER
        """)
        print("round_number 新增成功")
    else:
        print("round_number 已存在")

    # 新增 simulation_id
    if "simulation_id" not in existing_columns:
        conn.execute("""
            ALTER TABLE sensor_data
            ADD COLUMN simulation_id TEXT
        """)
        print("simulation_id 新增成功")
    else:
        print("simulation_id 已存在")

    conn.commit()

    # 顯示升級後的資料表結構
    print("\n===== 最新資料表結構 =====")

    cursor = conn.execute(
        "PRAGMA table_info(sensor_data)"
    )

    for row in cursor.fetchall():
        print(f"{row[1]} : {row[2]}")

    # 確認原本資料仍然存在
    count = conn.execute(
        "SELECT COUNT(*) FROM sensor_data"
    ).fetchone()[0]

    print(f"\n目前資料總筆數：{count}")

print("\n===== 資料庫升級完成 =====")