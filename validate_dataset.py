import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "factory.db"

if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

with sqlite3.connect(DB_PATH) as conn:

    # 找出最新的大量生成資料集
    latest = conn.execute("""
        SELECT simulation_id
        FROM sensor_data
        WHERE simulation_id LIKE 'ADV_%'
          AND LENGTH(simulation_id) = 40
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    if latest is None:
        raise SystemExit("找不到大量生成的資料集")

    dataset_id = latest[0].rsplit("_", 1)[0]
    pattern = dataset_id + "_*"

    print("===== 訓練資料品質檢查 =====")
    print("資料集：", dataset_id)

    # 資料總筆數
    total = conn.execute("""
        SELECT COUNT(*)
        FROM sensor_data
        WHERE simulation_id GLOB ?
    """, (pattern,)).fetchone()[0]

    print("資料總筆數：", total)

    # 模擬批次數量
    batches = conn.execute("""
        SELECT COUNT(DISTINCT simulation_id)
        FROM sensor_data
        WHERE simulation_id GLOB ?
    """, (pattern,)).fetchone()[0]

    print("模擬批次數：", batches)

    # 各機台資料筆數
    print("\n===== 各機台資料 =====")

    machines = conn.execute("""
        SELECT machine_id, COUNT(*)
        FROM sensor_data
        WHERE simulation_id GLOB ?
        GROUP BY machine_id
    """, (pattern,)).fetchall()

    for row in machines:
        print(row)

    # 狀態分布
    print("\n===== 設備狀態分布 =====")

    statuses = conn.execute("""
        SELECT status, COUNT(*)
        FROM sensor_data
        WHERE simulation_id GLOB ?
        GROUP BY status
    """, (pattern,)).fetchall()

    for status, count in statuses:
        print(
            status,
            count,
            f"({count / total * 100:.2f}%)"
        )

    # 檢查缺失值及無效標籤
    invalid = conn.execute("""
        SELECT COUNT(*)
        FROM sensor_data
        WHERE simulation_id GLOB ?
          AND (
            temperature IS NULL
            OR vibration IS NULL
            OR current IS NULL
            OR rpm IS NULL
            OR round_number IS NULL
            OR status IS NULL
            OR status NOT IN (
                'NORMAL', 'DEGRADING', 'ABNORMAL'
            )
          )
    """, (pattern,)).fetchone()[0]

    print("\n缺失值或無效標籤筆數：", invalid)

    # 檢查重複的機台與輪數
    duplicates = conn.execute("""
        SELECT COUNT(*)
        FROM (
            SELECT simulation_id, machine_id,
                   round_number
            FROM sensor_data
            WHERE simulation_id GLOB ?
            GROUP BY simulation_id, machine_id,
                     round_number
            HAVING COUNT(*) > 1
        )
    """, (pattern,)).fetchone()[0]

    print("重複紀錄群組數：", duplicates)

    # 檢查每批次是否完整
    incomplete = conn.execute("""
        SELECT COUNT(*)
        FROM (
            SELECT simulation_id
            FROM sensor_data
            WHERE simulation_id GLOB ?
            GROUP BY simulation_id
            HAVING COUNT(*) != 150
                OR COUNT(DISTINCT machine_id) != 3
                OR COUNT(DISTINCT round_number) != 50
        )
    """, (pattern,)).fetchone()[0]

    print("不完整批次數：", incomplete)

    if (
        total == 10500
        and batches == 70
        and invalid == 0
        and duplicates == 0
        and incomplete == 0
        and dict(machines) == {
            "M001": 3500,
            "M002": 3500,
            "M003": 3500
        }
        and {row[0] for row in statuses} == {
            "NORMAL", "DEGRADING", "ABNORMAL"
        }
    ):
        print("\n===== SUCCESS：資料驗收成功 =====")
    else:
        print("\n===== WARNING：資料需要檢查 =====")