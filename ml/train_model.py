
import sqlite3
import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "factory.db"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(exist_ok=True)

if not DB_PATH.is_file():
    raise FileNotFoundError(DB_PATH)

# 讀取最新完整訓練資料集
with sqlite3.connect(DB_PATH) as conn:

    latest = conn.execute("""
        SELECT simulation_id
        FROM sensor_data
        WHERE simulation_id LIKE 'ADV_%'
          AND LENGTH(simulation_id) = 40
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    if latest is None:
        raise RuntimeError("找不到訓練資料")

    dataset_id = latest[0].rsplit("_", 1)[0]

    df = pd.read_sql_query("""
        SELECT *
        FROM sensor_data
        WHERE simulation_id GLOB ?
        ORDER BY id
    """, conn, params=(dataset_id + "_*",))

features = [
    "temperature",
    "vibration",
    "current",
    "rpm"
]

labels = ["NORMAL", "DEGRADING", "ABNORMAL"]

# 按照模擬批次切分資料
batches = df["simulation_id"].unique()

assert len(df) == 10500
assert len(batches) == 70
assert df[features + ["status"]].notna().all().all()

split = int(len(batches) * 0.8)

train_batches = batches[:split]
test_batches = batches[split:]

train = df[df["simulation_id"].isin(train_batches)]
test = df[df["simulation_id"].isin(test_batches)]

# 模型一：目前設備狀態分類
print("===== 訓練設備狀態分類模型 =====")

model = RandomForestClassifier(
    n_estimators=150,
    max_depth=12,
    random_state=42,
    n_jobs=-1,
    class_weight="balanced"
)

model.fit(train[features], train["status"])

pred = model.predict(test[features])

accuracy = accuracy_score(test["status"], pred)

f1 = f1_score(
    test["status"], pred, average="macro"
)

matrix = confusion_matrix(
    test["status"], pred, labels=labels
)

print("訓練資料：", len(train))
print("測試資料：", len(test))
print("Accuracy:", accuracy)
print("Macro F1:", f1)

print(classification_report(
    test["status"], pred, labels=labels,
    zero_division=0
))

print("Confusion Matrix:")
print(matrix)

# 模型二：未來五輪內的異常風險
print("\n===== 訓練未來異常預測模型 =====")

future = df.sort_values([
    "simulation_id",
    "machine_id",
    "round_number"
]).copy()

group = future.groupby([
    "simulation_id",
    "machine_id"
])["status"]

future_columns = []

for step in range(1, 6):
    col = f"future_{step}"
    future[col] = group.shift(-step)
    future_columns.append(col)

future = future.dropna(
    subset=future_columns
).copy()

future = future[
    future["status"] != "ABNORMAL"
].copy()

future["risk"] = (
    future[future_columns]
    .eq("ABNORMAL")
    .any(axis=1)
    .astype(int)
)

risk_train = future[
    future["simulation_id"].isin(train_batches)
]

risk_test = future[
    future["simulation_id"].isin(test_batches)
]

assert risk_train["risk"].nunique() == 2

risk_model = RandomForestClassifier(
    n_estimators=150,
    max_depth=12,
    random_state=42,
    n_jobs=-1,
    class_weight="balanced"
)

risk_model.fit(
    risk_train[features],
    risk_train["risk"]
)

risk_pred = risk_model.predict(
    risk_test[features]
)

risk_accuracy = accuracy_score(
    risk_test["risk"], risk_pred
)

risk_f1 = f1_score(
    risk_test["risk"],
    risk_pred,
    zero_division=0
)

print("Risk Accuracy:", risk_accuracy)
print("Risk F1:", risk_f1)

print(classification_report(
    risk_test["risk"], risk_pred,
    zero_division=0
))

# 儲存模型及績效
joblib.dump({
    "model": model,
    "risk_model": risk_model,
    "features": features,
    "labels": labels,
    "accuracy": accuracy,
    "f1": f1,
    "risk_accuracy": risk_accuracy,
    "risk_f1": risk_f1,
    "confusion_matrix": matrix,
    "importance": model.feature_importances_,
    "dataset_id": dataset_id
}, MODEL_DIR / "factory_model.joblib")

print("\n===== SUCCESS =====")
print("兩個 AI 模型訓練完成")
print("模型已成功儲存")
