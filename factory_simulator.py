import sqlite3
import random
import time
import uuid
from pathlib import Path
from datetime import datetime, timezone

# 資料庫位置
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "factory.db"

if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

# 建立本次模擬的唯一批次編號
simulation_id = "SIM_" + uuid.uuid4().hex

# 三台機器的退化設定
machines = {
    "M001": {
        "degrading_start": 4,
        "abnormal_start": 8
    },
    "M002": {
        "degrading_start": 3,
        "abnormal_start": 6
    },
    "M003": {
        "degrading_start": 6,
        "abnormal_start": 10
    }
}

total_inserted = 0

print("===== 智慧工廠模擬器啟動 =====")
print(f"模擬批次：{simulation_id}")

with sqlite3.connect(DB_PATH) as conn:

    for round_number in range(1, 11):

        print(f"\n===== 第 {round_number} 輪 =====")

        for machine_id, settings in machines.items():

            # 異常狀態
            if round_number >= settings["abnormal_start"]:

                status = "ABNORMAL"

                temperature = round(random.uniform(75, 90), 2)
                vibration = round(random.uniform(0.75, 1.20), 2)
                current = round(random.uniform(11.5, 14.0), 2)
                rpm = random.randint(1150, 1350)

            # 退化狀態
            elif round_number >= settings["degrading_start"]:

                status = "DEGRADING"

                temperature = round(random.uniform(55, 65), 2)
                vibration = round(random.uniform(0.40, 0.65), 2)
                current = round(random.uniform(9.2, 11.0), 2)
                rpm = random.randint(1350, 1450)

            # 正常狀態
            else:

                status = "NORMAL"

                temperature = round(random.uniform(40, 50), 2)
                vibration = round(random.uniform(0.15, 0.35), 2)
                current = round(random.uniform(7.5, 9.0), 2)
                rpm = random.randint(1450, 1550)

            # 紀錄時間
            timestamp = datetime.now(timezone.utc).isoformat(
                timespec="seconds"
            )

            # 將完整資料寫入 SQLite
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

            # 顯示感測資料
            print("------------------------------")
            print(f"機台：{machine_id}")
            print(f"狀態：{status}")
            print(f"溫度：{temperature} °C")
            print(f"震動：{vibration} mm/s")
            print(f"電流：{current} A")
            print(f"轉速：{rpm} RPM")
            print(f"模擬輪數：{round_number}")

        # 每輪儲存三台機器的資料
        conn.commit()
        total_inserted += len(machines)

        print("本輪資料已成功寫入 SQLite")

        time.sleep(1)

print("\n===== 模擬完成 =====")
print(f"模擬批次：{simulation_id}")
print(f"本次共新增 {total_inserted} 筆資料")