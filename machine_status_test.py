import random

machines = {
    "M001": "NORMAL",
    "M002": "DEGRADING",
    "M003": "ABNORMAL"
}

for machine_id, status in machines.items():

    if status == "NORMAL":
        temperature = round(random.uniform(40, 50), 2)

    elif status == "DEGRADING":
        temperature = round(random.uniform(55, 65), 2)

    else:
        temperature = round(random.uniform(75, 90), 2)

    print("------------------------------")
    print(f"機台：{machine_id}")
    print(f"狀態：{status}")
    print(f"溫度：{temperature} °C")