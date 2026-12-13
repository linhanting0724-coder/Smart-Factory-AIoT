import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "factory.db"

if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

with sqlite3.connect(DB_PATH) as conn:

    # 找出最新的模擬批次
    latest = conn.execute("""
        SELECT simulation_id
        FROM sensor_data
        WHERE simulation_id IS NOT NULL
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    if latest is None:
        raise SystemExit("目前沒有帶標籤的訓練資料")

    simulation_id = latest[0]

    print("===== 機器學習訓練資料 =====")
    print("最新模擬批次：", simulation_id)

    # 查詢最新五筆資料
    rows = conn.execute("""
        SELECT machine_id, temperature,
               vibration, current, rpm,
               status, round_number
        FROM sensor_data
        WHERE simulation_id = ?
        ORDER BY id DESC
        LIMIT 5
    """, (simulation_id,)).fetchall()

    for row in rows:
        print(row)

    # 統計三種設備狀態
    print("\n===== 設備狀態統計 =====")

    results = conn.execute("""
        SELECT status, COUNT(*)
        FROM sensor_data
        WHERE simulation_id = ?
        GROUP BY status
    """, (simulation_id,)).fetchall()

    for status, count in results:
        print(status, ":", count)

    # 統計各機台資料筆數
    print("\n===== 各機台資料筆數 =====")

    machines = conn.execute("""
        SELECT machine_id, COUNT(*)
        FROM sensor_data
        WHERE simulation_id = ?
        GROUP BY machine_id
    """, (simulation_id,)).fetchall()

    for machine_id, count in machines:
        print(machine_id, ":", count)

    # 統計全部完整標記資料
    total = conn.execute("""
        SELECT COUNT(*)
        FROM sensor_data
        WHERE status IN ('NORMAL', 'DEGRADING', 'ABNORMAL')
        AND round_number IS NOT NULL
        AND simulation_id IS NOT NULL
    """).fetchone()[0]

    print("\n累積訓練資料：", total, "筆")

print("===== 資料檢查完成 =====")