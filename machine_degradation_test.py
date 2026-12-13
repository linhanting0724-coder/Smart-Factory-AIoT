import random
import time

machine_id = "M001"

print("===== M001 機器退化模擬器 =====")

for round_number in range(1, 10):

    if round_number <= 3:
        status = "NORMAL"
        temperature = round(random.uniform(40, 50), 2)

    elif round_number <= 6:
        status = "DEGRADING"
        temperature = round(random.uniform(55, 65), 2)

    else:
        status = "ABNORMAL"
        temperature = round(random.uniform(75, 90), 2)

    print("------------------------------")
    print(f"第 {round_number} 輪")
    print(f"機台：{machine_id}")
    print(f"狀態：{status}")
    print(f"溫度：{temperature} °C")

    time.sleep(1)

print("===== 模擬完成 =====")