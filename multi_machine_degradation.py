import random
import time
from datetime import datetime, timezone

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

print("===== 智慧工廠三台機器感測模擬 =====")

for round_number in range(1, 11):

    print(f"\n========== 第 {round_number} 輪 ==========")

    for machine_id, settings in machines.items():

        if round_number >= settings["abnormal_start"]:
            status = "ABNORMAL"

            temperature = round(random.uniform(75, 90), 2)
            vibration = round(random.uniform(0.75, 1.20), 2)
            current = round(random.uniform(11.5, 14.0), 2)
            rpm = random.randint(1150, 1350)

        elif round_number >= settings["degrading_start"]:
            status = "DEGRADING"

            temperature = round(random.uniform(55, 65), 2)
            vibration = round(random.uniform(0.40, 0.65), 2)
            current = round(random.uniform(9.2, 11.0), 2)
            rpm = random.randint(1350, 1450)

        else:
            status = "NORMAL"

            temperature = round(random.uniform(40, 50), 2)
            vibration = round(random.uniform(0.15, 0.35), 2)
            current = round(random.uniform(7.5, 9.0), 2)
            rpm = random.randint(1450, 1550)

        timestamp = datetime.now(timezone.utc).isoformat(
            timespec="seconds"
        )

        print("------------------------------")
        print(f"機台：{machine_id}")
        print(f"狀態：{status}")
        print(f"溫度：{temperature} °C")
        print(f"震動：{vibration} mm/s")
        print(f"電流：{current} A")
        print(f"轉速：{rpm} RPM")
        print(f"時間：{timestamp}")

    time.sleep(1)

print("\n===== 模擬完成 =====")