# 🏭 AIoT 智慧工廠預測性維護與決策輔助系統

**AIoT-Driven Smart Factory Predictive Maintenance and LLM-Based Decision Support System**

## 課程與專題基本資料

| 項目 | 內容 |
|---|---|
| 課程名稱 | AIoT產品發展與實作 |
| 學號 | 113401522 |
| 姓名 | 林翰霆 |
| 指導老師 | 劉書銘、陳炫碩 |
| 專題類型 | 個人 AI 應用專案 |
| 開發年度 | 2026 |

## 專題線上展示

- [智慧工廠系統 Live Demo](https://smart-factory-aiot-demo.streamlit.app)

線上版本提供智慧工廠設備監控、歷史資料分析及
AI 模型績效展示。完整的 AI 維護助手需搭配本地
Ollama 服務，並於課堂報告時進行實機展示。


![Python](https://img.shields.io/badge/Python-3.12-3776AB) ![SQLite](https://img.shields.io/badge/Database-SQLite-003B57) ![ML](https://img.shields.io/badge/ML-Random%20Forest-orange) ![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B) ![Ollama](https://img.shields.io/badge/LLM-Ollama-333333)

## 1. 專題簡介 Project Overview

本專題結合人工智慧物聯網（AIoT）、SQLite 資料庫、Random Forest 機器學習及本地大型語言模型（LLM），建立智慧工廠設備健康監控、異常風險預測與維護決策輔助系統。

透過 Python 模擬三台工業設備的感測器資料，將資料儲存至 SQLite，再利用機器學習分析設備健康狀態及未來異常風險，並以 Streamlit 提供互動式視覺化介面。Ollama 本地語言模型則根據系統提供的資料生成中文維護建議。

本系統為模擬環境下的概念驗證（Proof of Concept），不需要實體感測器即可展示智慧製造的資料分析與決策流程。

## 2. 研究動機與目的 Motivation & Objectives

傳統設備維護常依賴定期檢查或故障後維修，可能造成非預期停機、維修資源浪費與生產效率下降。本專題探索如何整合感測資料、機器學習及生成式 AI，提供更容易理解的設備健康資訊與維護決策依據。

- 建立可重複產生設備退化資料的虛擬感測器環境。
- 透過 SQL 集中儲存與查詢設備資料。
- 使用 Random Forest 辨識正常、退化及異常狀態。
- 展示未來五輪異常風險分數，輔助預防性維護。
- 透過本地 LLM 提供自然語言分析與維護建議。
- 建立可操作的智慧工廠儀表板。

## 3. 系統架構 System Architecture

```mermaid
flowchart TD
    A[Python 虛擬感測器 M001 / M002 / M003] --> B[SQLite 資料庫]
    B --> C[資料處理與特徵建立]
    C --> D[Random Forest 模型]
    B --> E[Streamlit 智慧工廠儀表板]
    D --> E
    E --> F[Ollama 本地 LLM]
    F --> G[中文維護分析與建議]
    G --> E
```

## 4. 系統功能 System Features

| 功能 | 說明 |
|---|---|
| 設備監控中心 | 顯示三台設備的感測數值、健康狀態及異常風險分數，支援模擬時間切換與自動播放。 |
| 歷史資料分析 | 觀察不同模擬批次及設備的感測數值變化與退化趨勢。 |
| AI 模型績效 | 透過分類績效、混淆矩陣及特徵重要性了解模型表現。 |
| AI 維護助手 | 使用 Ollama 本地模型，根據選定的設備資料及模型輸出提供中文分析與維護建議。 |

## 5. 模擬資料 Dataset

| 項目 | 數量 |
|---|---:|
| 模擬設備 | 3 台 |
| 模擬批次 | 70 批 |
| 感測資料 | 10,500 筆 |
| 每台設備資料 | 3,500 筆 |

感測欄位包括溫度（°C）、震動（mm/s）、電流（A）、轉速（RPM）。資料另包含設備編號、時間、模擬批次、輪數及狀態標籤。

設備狀態分為 NORMAL（正常）、DEGRADING（退化）、ABNORMAL（異常）。

## 6. 機器學習成果 Machine Learning Results

本專題使用 Random Forest 進行設備狀態分類，並在儀表板展示未來五輪異常風險分數。

以下為專題開發過程中展示的狀態分類混淆矩陣（列為模擬真實標籤，欄為預測標籤）：

| 真實 / 預測 | NORMAL | DEGRADING | ABNORMAL |
|---|---:|---:|---:|
| NORMAL | 414 | 50 | 0 |
| DEGRADING | 61 | 456 | 38 |
| ABNORMAL | 0 | 85 | 996 |

- 評估資料：2,100 筆
- 正確分類：1,866 筆
- 狀態分類準確率：約 **88.86%**
- 異常狀態召回率：約 **92.14%**（996 / 1,081）

上述數字取自開發時的分類混淆矩陣，並非未來五輪風險模型的準確率。若重新訓練，請以最新實際評估結果為準。模擬資料的績效不能直接推論至真實工廠。

## 7. 使用技術 Technology Stack

| 技術 | 用途 |
|---|---|
| Python 3.12 | 模擬、資料處理與系統整合 |
| SQLite / SQL | 資料儲存與查詢 |
| pandas | 資料分析與處理 |
| scikit-learn | Random Forest 模型訓練與評估 |
| joblib | 模型儲存與載入 |
| Streamlit | 互動式網頁儀表板 |
| Plotly | 資料視覺化 |
| Ollama / Qwen2.5 3B | 本地自然語言維護助手 |
| Git / GitHub | 版本管理與專題分享 |

## 8. 專案結構 Project Structure

```text
smart_factory_aiot/
├── data/
│   └── factory.db
├── ml/
│   ├── load_dataset.py
│   └── train_model.py
├── models/
│   └── factory_model.joblib
├── app.py
├── database.py
├── advanced_simulator.py
├── generate_training_data.py
├── validate_dataset.py
├── requirements.txt
├── .gitignore
└── README.md
```

其他模擬、資料庫升級及測試程式亦保留於專案中。

## 9. 安裝與執行 Installation & Usage

建議使用 Python 3.12。以下指令適用於 Windows PowerShell。先從 GitHub 下載或 clone 本專案，解壓縮（如適用）後，在專案根目錄開啟終端機。

### 建立 Python 環境及安裝套件

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 安裝本地 AI 模型（使用 AI 維護助手時需要）

從 [Ollama 官方網站](https://ollama.com/download) 安裝 Ollama，啟動 Ollama 後執行：

```powershell
ollama pull qwen2.5:3b
```

確認模型名稱與 `app.py` 中的設定一致，並確保 Ollama 本地服務正在執行。

### 啟動智慧工廠網頁

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

開啟瀏覽器：[http://localhost:8501](http://localhost:8501)

已提供模擬資料庫及訓練完成的模型，正常情況下可直接啟動，不需要先重新生成資料或訓練模型。請僅載入可信來源的 joblib 模型。

## 10. 成果展示 Demo

本機版可透過側邊欄切換四大功能、模擬批次及時間輪數，觀察設備健康變化，並向 AI 維護助手提出問題，例如：

- 目前哪台設備最需要維護？
- 三台設備的健康狀態有何差異？
- 根據現有資料，應優先檢查哪些項目？

GitHub 儲存庫提供原始程式碼與模型；GitHub 本身不會執行 Streamlit 或 Ollama。本機 AI 助手需要可用的 Ollama 服務。線上展示版若另行部署，功能可能與本機版不同。

## 11. 研究限制與未來發展 Limitations & Future Work

- 目前使用模擬資料，並非真實工廠即時監控。
- 異常風險分數是模型估計值，不代表已經過真實設備校準的故障機率。
- LLM 建議可能出現錯誤或不完整資訊，不能取代工程師判斷。
- 未來可串接實體 IoT 感測器、MQTT、ERP 或維護管理系統，並使用真實設備資料驗證模型。

## 12. 專題成果 Conclusion

本專題展示從虛擬感測器、SQL 資料管理、機器學習，到互動式網頁與本地生成式 AI 的完整整合流程，探索 AIoT 在智慧製造、設備健康管理及預測性維護中的應用潛力。

## 13. 與課程內容的關聯 Course Relevance

本專題以「AIoT產品發展與實作」為核心，將人工智慧、物聯網、資料庫管理、機器學習及大型語言模型整合為具有實際應用情境的智慧工廠系統。

| 技術領域 | 本專題實作內容 |
|---|---|
| AIoT 物聯網應用 | 建立虛擬工業感測器，模擬設備運作與退化過程 |
| 資料庫管理 | 使用 SQLite 與 SQL 儲存、查詢及分析感測資料 |
| 機器學習 | 使用 Random Forest 進行設備健康狀態分類與異常風險分析 |
| 生成式人工智慧 | 結合 Ollama 本地大型語言模型，提供中文維護建議 |
| 產品介面開發 | 使用 Streamlit 與 Plotly 建立互動式監控平台 |
| 系統整合 | 整合感測、資料儲存、模型推論及決策輔助功能 |
| 產品部署 | 透過 GitHub 進行版本管理，並使用 Streamlit Community Cloud 部署展示系統 |

本專題從問題發現、產品構想、系統架構設計、資料模擬、模型訓練，到介面開發與部署，實際經歷 AIoT 產品的完整原型開發流程。

透過本次實作，除了理解人工智慧與物聯網的技術原理，也進一步探索如何將不同技術整合為能夠解決產業問題的應用產品，展現 AIoT 在智慧製造、預測性維護及決策輔助領域的應用價值。