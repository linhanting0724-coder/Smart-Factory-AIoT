import sqlite3
import random
import uuid
from pathlib import Path
from datetime import datetime, timezone

# ==============================
# 1. 基本設定
# ==============================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "factory.db"

if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

BATCHES = 70
ROUNDS = 50

# 本次資料生成任務的識別碼
dataset_id = "ADV_" + uuid.uuid4().hex

# 三台機器的基本設定
base_machines = {
    "M001": {
        "base_temp": 43,
        "base_vibration": 0.22,
        "base_current": 8.0,
        "base_rpm": 1500
    },
    "M002": {
        "base_temp": 48,
        "base_vibration": 0.28,
        "base_current": 8.5,
        "base_rpm": 1480
    },
    "M003": {
        "base_temp": 40,
        "base_vibration": 0.18,
        "base_current": 7.6,
        "base_rpm": 1520
    }
}

total_inserted = 0

print("===== 大量訓練資料生成 =====")
print("資料集編號：", dataset_id)
print("預計生成批次：", BATCHES)
print("每批次輪數：", ROUNDS)

# ==============================
# 2. 連接資料庫
# ==============================

with sqlite3.connect(DB_PATH) as conn:

    # 檢查必要欄位
    columns = {
        row[1] for row in conn.execute(
            "PRAGMA table_info(sensor_data)"
        )
    }

    required = {
        "machine_id", "temperature", "vibration",
        "current", "rpm", "timestamp", "status",
        "round_number", "simulation_id"
    }

    if not required.issubset(columns):
        raise RuntimeError(
            f"缺少欄位：{required - columns}"
        )

    # ==============================
    # 3. 執行多次模擬實驗
    # ==============================

    for batch in range(1, BATCHES + 1):

        simulation_id = (
            f"{dataset_id}_{batch:03d}"
        )

        machines = {
            key: value.copy()
            for key, value in base_machines.items()
        }

        # 每次實驗重新初始化設備
        for machine in machines.values():

            machine["degradation"] = random.uniform(
                0, 0.10
            )

            machine["degradation_rate"] = random.uniform(
                0.018, 0.035
            )

        batch_rows = []

        # ==============================
        # 4. 產生感測資料
        # ==============================

        for round_number in range(1, ROUNDS + 1):

            for machine_id, machine in machines.items():

                machine["degradation"] += (
                    machine["degradation_rate"]
                    * random.uniform(0.7, 1.3)
                )

                degradation = min(
                    machine["degradation"], 1.0
                )

                # 判斷設備狀態
                if degradation < 0.35:
                    status = "NORMAL"

                elif degradation < 0.70:
                    status = "DEGRADING"

                else:
                    status = "ABNORMAL"

                # 溫度
                temperature = round(
                    machine["base_temp"]
                    + degradation * 35
                    + random.gauss(0, 3.5), 2
                )

                # 震動
                vibration = round(
                    max(
                        0.01,
                        machine["base_vibration"]
                        + degradation * 0.85
                        + random.gauss(0, 0.08)
                    ), 2
                )

                # 電流
                current = round(
                    machine["base_current"]
                    + degradation * 5
                    + random.gauss(0, 0.5), 2
                )

                # 轉速
                rpm = int(
                    machine["base_rpm"]
                    - degradation * 300
                    + random.gauss(0, 35)
                )

                timestamp = datetime.now(
                    timezone.utc
                ).isoformat(timespec="milliseconds")

                batch_rows.append((
                    machine_id,
                    temperature,
                    vibration,
                    current,
                    rpm,
                    timestamp,
                    status,
                    round_number,
                    simulation_id
                ))

        # ==============================
        # 5. 批次寫入 SQLite
        # ==============================

        conn.executemany("""
            INSERT INTO sensor_data (
                machine_id,
                temperature,
                vibration,
                current,
                rpm,
                timestamp,
                status,
                round_number,
                simulation_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, batch_rows)

        conn.commit()

        total_inserted += len(batch_rows)

        print(
            f"批次 {batch}/{BATCHES} 完成 | "
            f"新增 {len(batch_rows)} 筆 | "
            f"累積 {total_inserted} 筆"
        )

print("\n===== 資料生成完成 =====")
print("資料集編號：", dataset_id)
print("完成批次：", BATCHES)
print("本次新增資料：", total_inserted, "筆")