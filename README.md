# Stock Monitoring & Analysis Tools

這是一個股票監控與分析的工具組，包含即時價格監控警告 (`main.py`) 與技術分析圖表繪製 (`plot_stocks.py`)。

## 功能介紹

### 1. 股票價格監控 (`main.py`)
- 每 10 秒監控一次股價。
- 當價格低於設定的「目標價」時，發出警告並記錄到 `alerts.json`。

### 2. 技術分析圖表 (`plot_stocks.py`)
- 自動繪製 K 線圖 (Candlestick Chart)。
- **移動平均線 (MA)**：支援 5, 10, 20, 60, 120 日均線。
- **糾結區域偵測**：自動標記均線糾結的區域 (箱型整理)。
- **訊號偵測**：
  - **黃金交叉 (▲)**：短線穿過長線，轉強訊號。
  - **死亡交叉 (▼)**：短線跌破長線，轉弱訊號。
  - **跌破季線 (▼)**：橘色箭頭，戰術級減碼警告。
  - **跌破半年線 (X)**：黑色叉叉，戰略級撤退警告。
- **自動補資料**：自動下載足夠長的歷史資料，確保長天期均線 (如 120MA) 顯示完整。

## 快速開始 (Quick Start)

### 1. 下載專案
```bash
git clone <your-repo-url>
cd Stock
```

### 2. 建立並啟動虛擬環境 (推薦)
為了避免套件衝突，建議使用虛擬環境：

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```cmd
rm -rf venv && python3 -m venv venv && ./venv/bin/pip install -r requirements.txt

./venv/bin/python main.py

./venv/bin/python plot_stocks.py
```

### 3. 安裝依賴套件
```bash
pip install -r requirements.txt
```

---

## 使用說明

### 執行股價監控
```bash
python main.py
```
*設定方式：打開 `main.py` 修改 `STOCK_ALERTS` 字典。*

### 執行圖表分析
```bash
python plot_stocks.py
```
*設定方式：打開 `plot_stocks.py` 上方的設定區塊，您可以調整：*
- `STOCK_SYMBOLS`: 要分析的股票代碼 (台股請加 .TW)。
- `SHOW_MA`: 開啟/關閉特定的均線。
- `ENABLE_...`: 開啟/關閉各種偵測功能 (糾結、交叉、跌破)。
- `TIME_PERIOD`: 圖表顯示的時間範圍 (如 '1y', '6mo')。

## 輸出結果
- 監控警告紀錄：`alerts.json` (被 git忽略)
- 分析圖表圖片：`DATA_*.png` (被 git忽略)

## 注意事項
- 本工具使用 `yfinance` 抓取公開資料，可能會有延遲或缺漏 (如跳空缺口)。
- 投資有風險，程式訊號僅供參考，請自我判斷。

