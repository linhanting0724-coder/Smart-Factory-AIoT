import sqlite3
import random
import uuid
import time
from pathlib import Path
from datetime import datetime, timezone

# ==============================
# 1. 資料庫設定
# ==============================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "factory.db"

if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

# 模擬參數
ROUNDS = 50
DELAY = 0.1

simulation_id = "ADV_" + uuid.uuid4().hex

# ==============================
# 2. 三台機器的基本設定
# ==============================

machines = {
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

# ==============================
# 3. 初始化設備退化程度
# ==============================

for machine in machines.values():

    machine["degradation"] = random.uniform(0, 0.10)

    machine["degradation_rate"] = random.uniform(
        0.018, 0.035
    )

# ==============================
# 4. 開始模擬
# ==============================

total_inserted = 0

print("===== 進階智慧工廠模擬器 =====")
print("模擬批次：", simulation_id)

with sqlite3.connect(DB_PATH) as conn:

    for round_number in range(1, ROUNDS + 1):

        print(f"\n===== 第 {round_number} 輪 =====")

        for machine_id, machine in machines.items():

            # 設備逐漸退化
            machine["degradation"] += (
                machine["degradation_rate"]
                * random.uniform(0.7, 1.3)
            )

            degradation = min(
                machine["degradation"], 1.0
            )

            # ==============================
            # 5. 判斷真實模擬狀態
            # ==============================

            if degradation < 0.35:
                status = "NORMAL"

            elif degradation < 0.70:
                status = "DEGRADING"

            else:
                status = "ABNORMAL"

            # ==============================
            # 6. 產生感測數值與雜訊
            # ==============================

            temperature = round(
                machine["base_temp"]
                + degradation * 35
                + random.gauss(0, 3.5), 2
            )

            vibration = round(
                max(
                    0.01,
                    machine["base_vibration"]
                    + degradation * 0.85
                    + random.gauss(0, 0.08)
                ), 2
            )

            current = round(
                machine["base_current"]
                + degradation * 5
                + random.gauss(0, 0.5), 2
            )

            rpm = int(
                machine["base_rpm"]
                - degradation * 300
                + random.gauss(0, 35)
            )

            timestamp = datetime.now(
                timezone.utc
            ).isoformat(timespec="milliseconds")

            # ==============================
            # 7. 寫入 SQLite
            # ==============================

            conn.execute("""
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
            """, (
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

            total_inserted += 1

            print(
                f"{machine_id} | "
                f"{status} | "
                f"退化程度：{degradation:.3f} | "
                f"溫度：{temperature} | "
                f"震動：{vibration} | "
                f"電流：{current} | "
                f"轉速：{rpm}"
            )

        conn.commit()
        time.sleep(DELAY)

print("\n===== 進階模擬完成 =====")
print("模擬批次：", simulation_id)
print("本次新增資料：", total_inserted, "筆")