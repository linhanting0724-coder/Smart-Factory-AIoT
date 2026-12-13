import random
import time
from datetime import datetime, timezone

machines = ["M001", "M002", "M003"]

print("===== 智慧工廠三台虛擬機器啟動 =====")
print("按 Ctrl + C 可以停止模擬器")

round_number = 0

try:
    while True:
        round_number += 1
        print(f"\n========== 第 {round_number} 輪感測 ==========")

        for machine_id in machines:
            if machine_id == "M001":
                temperature = round(random.uniform(40, 50), 2)
                vibration = round(random.uniform(0.15, 0.35), 2)
                current = round(random.uniform(7.5, 9.0), 2)
                rpm = random.randint(1450, 1550)

            elif machine_id == "M002":
                temperature = round(random.uniform(45, 55), 2)
                vibration = round(random.uniform(0.25, 0.45), 2)
                current = round(random.uniform(8.5, 10.0), 2)
                rpm = random.randint(1350, 1450)

            else:
                temperature = round(random.uniform(38, 48), 2)
                vibration = round(random.uniform(0.10, 0.30), 2)
                current = round(random.uniform(7.0, 8.5), 2)
                rpm = random.randint(1500, 1600)

            timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

            print("\n------------------------------")
            print(f"機台：{machine_id}")
            print(f"溫度：{temperature} °C")
            print(f"震動：{vibration} mm/s")
            print(f"電流：{current} A")
            print(f"轉速：{rpm} RPM")
            print(f"時間：{timestamp}")

        print("\n等待 3 秒...")
        time.sleep(3)

except KeyboardInterrupt:
    print("\n模擬器已停止")