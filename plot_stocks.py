import yfinance as yf
import mplfinance as mpf
import os
import pandas as pd
import numpy as np

# 在這裡設定股票代碼清單
STOCK_SYMBOLS = [
    'ADBE'
]

# 設定功能開關
# 1. 均線顯示設定 (True: 顯示, False: 隱藏)
SHOW_MA = {
    5: True,
    10: True,
    20: True,
    60: True,
    120: False
}

# 2. 均線顏色設定
MA_COLORS_MAP = {
    5: 'blue',
    10: 'gold',
    20: 'magenta',
    60: 'green',
    120: 'purple'
}

# 3. 糾結區域偵測設定
ENABLE_TANGLE_DETECTION = True
TANGLE_THRESHOLD_PERCENT = 3.0  # 均線最大值與最小值的差距在 3% 以內視為糾結

# 4. 時間範圍設定
# 可選: '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max'
TIME_PERIOD = '1y'

# 5. 黃金交叉/死亡交叉設定
ENABLE_CROSSOVER_DETECTION = True
CROSSOVER_SHORT_MA = 20
CROSSOVER_LONG_MA = 60

# 6. 跌破均線警告設定 (季線/半年線)
ENABLE_MA_BREAKDOWN_DETECTION = True
# 定義監控的均線與警報類型
MA_BREAKDOWN_CONFIG = [
    {'ma': 60,  'label': '戰術警報 (跌破季線)',   'color': 'orange', 'marker': 'v'},
    {'ma': 120, 'label': '戰略警報 (跌破半年線)', 'color': 'black',  'marker': 'x'}
]

# Helper function to find contiguous regions
def find_contiguous_regions(bool_series):
    regions = []
    start = None
    for i, (index, val) in enumerate(bool_series.items()):
        if val and start is None:
            start = index
        elif not val and start is not None:
            regions.append((start, bool_series.index[i-1]))
            start = None
    if start is not None:
        regions.append((start, bool_series.index[-1]))
    return regions

def plot_stock(symbol):
    print(f"Fetching data for {symbol}...")
    try:
        # 自動決定下載範圍 (Download Period)
        # 原理：為了讓長天期均線 (如 120MA) 在圖表最左邊就有數值，我們需要更多的歷史資料來計算
        download_period_map = {
            '1d': '1mo', '5d': '3mo', '1mo': '1y', '3mo': '1y', 
            '6mo': '2y', 'ytd': '2y', '1y': '2y', '2y': '5y', 
            '5y': '10y', '10y': 'max', 'max': 'max'
        }
        # 根據設定的 TIME_PERIOD 取得對應的下載長度
        download_period = download_period_map.get(TIME_PERIOD, 'max')
        
        # 下載資料
        df = yf.download(symbol, period=download_period)
        
        # 處理 yfinance 回傳 MultiIndex 的情況
        if hasattr(df.columns, 'nlevels') and df.columns.nlevels > 1:
             df.columns = df.columns.droplevel(1)

        if df.empty:
            print(f"No data found for {symbol}")
            return
            
        # 準備要計算與顯示的均線
        active_mas = [ma for ma, enabled in SHOW_MA.items() if enabled]
        active_colors = [MA_COLORS_MAP[ma] for ma in active_mas]
        
        # 確保所有需要的 MA 都有被計算 (顯示用的 + 交叉偵測用的 + 跌破偵測用的)
        required_mas = set(active_mas)
        if ENABLE_CROSSOVER_DETECTION:
            required_mas.add(CROSSOVER_SHORT_MA)
            required_mas.add(CROSSOVER_LONG_MA)
        if ENABLE_MA_BREAKDOWN_DETECTION:
            for cfg in MA_BREAKDOWN_CONFIG:
                required_mas.add(cfg['ma'])

        # 計算所需的均線 (在完整的數據上計算，確保有值)
        ma_data = pd.DataFrame(index=df.index)
        for ma in required_mas:
            ma_data[f'MA{ma}'] = df['Close'].rolling(window=ma).mean()
            
        # --- 裁切數據 (Slicing) 以符合使用者想看的時間範圍 ---
        # 為了避免均線計算完後圖表顯示過長，我們這裡才進行裁切
        if TIME_PERIOD != 'max':
            slice_start_date = None
            last_date = df.index[-1]
            
            # 使用 DateOffset 計算起始日
            if TIME_PERIOD == '1d': slice_start_date = last_date - pd.DateOffset(days=1)
            elif TIME_PERIOD == '5d': slice_start_date = last_date - pd.DateOffset(days=5)
            elif TIME_PERIOD == '1mo': slice_start_date = last_date - pd.DateOffset(months=1)
            elif TIME_PERIOD == '3mo': slice_start_date = last_date - pd.DateOffset(months=3)
            elif TIME_PERIOD == '6mo': slice_start_date = last_date - pd.DateOffset(months=6)
            elif TIME_PERIOD == '1y': slice_start_date = last_date - pd.DateOffset(years=1)
            elif TIME_PERIOD == '2y': slice_start_date = last_date - pd.DateOffset(years=2)
            elif TIME_PERIOD == '5y': slice_start_date = last_date - pd.DateOffset(years=5)
            elif TIME_PERIOD == '10y': slice_start_date = last_date - pd.DateOffset(years=10)
            elif TIME_PERIOD == 'ytd': slice_start_date = pd.Timestamp(year=last_date.year, month=1, day=1)
            
            if slice_start_date:
                # 裁切主資料與 MA 資料
                # 注意：只要大於 slice_start_date 即可
                mask = df.index >= slice_start_date
                df = df.loc[mask]
                ma_data = ma_data.loc[mask] 

        # 偵測糾結區域
            last_date = df.index[-1]
            
            # 使用 DateOffset 計算起始日
            if TIME_PERIOD == '1d': slice_start_date = last_date - pd.DateOffset(days=1)
            elif TIME_PERIOD == '5d': slice_start_date = last_date - pd.DateOffset(days=5)
            elif TIME_PERIOD == '1mo': slice_start_date = last_date - pd.DateOffset(months=1)
            elif TIME_PERIOD == '3mo': slice_start_date = last_date - pd.DateOffset(months=3)
            elif TIME_PERIOD == '6mo': slice_start_date = last_date - pd.DateOffset(months=6)
            elif TIME_PERIOD == '1y': slice_start_date = last_date - pd.DateOffset(years=1)
            elif TIME_PERIOD == '2y': slice_start_date = last_date - pd.DateOffset(years=2)
            elif TIME_PERIOD == '5y': slice_start_date = last_date - pd.DateOffset(years=5)
            elif TIME_PERIOD == '10y': slice_start_date = last_date - pd.DateOffset(years=10)
            elif TIME_PERIOD == 'ytd': slice_start_date = pd.Timestamp(year=last_date.year, month=1, day=1)
            
            if slice_start_date:
                # 裁切主資料與 MA 資料
                # 注意：只要大於 slice_start_date 即可
                mask = df.index >= slice_start_date
                df = df.loc[mask]
                ma_data = ma_data.loc[mask] 

        # 偵測糾結區域
        alines_config = []
        # 注意: 這裡只對 SHOW_MA 裡開啟的均線做糾結運算
        tangle_mas = [ma for ma, enabled in SHOW_MA.items() if enabled]

        if ENABLE_TANGLE_DETECTION and len(tangle_mas) >= 2:
            # 取出 tangle_mas 對應的數據
            tangle_cols = [f'MA{ma}' for ma in tangle_mas]
            # 檢查是否所有必要的 MA 都有數據
            if all(col in ma_data.columns for col in tangle_cols):
                # 只取有足夠數據的行 (避免前端 NaN)
                valid_idx = ma_data[tangle_cols].dropna().index
                
                # 對每一天計算：(Max MA - Min MA) / Min MA
                current_mas = ma_data.loc[valid_idx, tangle_cols]
            max_ma = current_mas.max(axis=1)
            min_ma = current_mas.min(axis=1)
            diff_percent = ((max_ma - min_ma) / min_ma) * 100
            
            is_tangled = diff_percent <= TANGLE_THRESHOLD_PERCENT
            
            # 找出連續的糾結區域
            tangled_regions = find_contiguous_regions(is_tangled)
            
            # 建立畫紅框的設定 (alines)
            for start_date, end_date in tangled_regions:
                # 取得該區域的價格範圍 (用 OHLC 或 MA 範圍)
                region_data = df.loc[start_date:end_date]
                if region_data.empty: continue
                # 為了框住所有 K 線，取 High 的 max 和 Low 的 min
                # 如果只想框住均線，可以改用 max_ma 和 min_ma
                box_top = region_data['High'].max()
                box_bottom = region_data['Low'].min()
                
                # 稍微擴大一點框框，比較好看
                margin = (box_top - box_bottom) * 0.05
                # Avoid margin being 0 if box_top == box_bottom
                if margin == 0: margin = box_top * 0.01 
                
                # 轉換日期為字串格式 (mplfinance alines 需要)
                d1 = start_date.strftime('%Y-%m-%d')
                d2 = end_date.strftime('%Y-%m-%d')
                
                # 定義矩形五個點 (左下->左上->右上->右下->左下)
                box_lines = [(d1, box_bottom - margin), (d1, box_top + margin), 
                             (d2, box_top + margin), (d2, box_bottom - margin), 
                             (d1, box_bottom - margin)]
                alines_config.append(box_lines)

        # 準備交叉訊號
        addplots = []
        if ENABLE_CROSSOVER_DETECTION:
            short_ma_vals = ma_data[f'MA{CROSSOVER_SHORT_MA}']
            long_ma_vals = ma_data[f'MA{CROSSOVER_LONG_MA}']
            
            # diff = Short - Long
            diff = short_ma_vals - long_ma_vals
            
            # 找出穿越點
            golden_cross = [np.nan] * len(df)
            death_cross = [np.nan] * len(df)
            
            diff_vals = diff.values
            for i in range(1, len(diff_vals)):
                # Skip if any NaN
                if np.isnan(diff_vals[i]) or np.isnan(diff_vals[i-1]):
                    continue
                
                s_val = short_ma_vals.iloc[i]
                l_val = long_ma_vals.iloc[i]
                    
                # Golden Cross
                if diff_vals[i] > 0 and diff_vals[i-1] < 0:
                    golden_cross[i] = df['High'].iloc[i] * 1.02 
                    print(f"  [訊號] {df.index[i].date()} 黃金交叉 (MA{CROSSOVER_SHORT_MA}={s_val:.2f} > MA{CROSSOVER_LONG_MA}={l_val:.2f})")
                
                # Death Cross
                elif diff_vals[i] < 0 and diff_vals[i-1] > 0:
                    death_cross[i] = df['Low'].iloc[i] * 0.98
                    print(f"  [訊號] {df.index[i].date()} 死亡交叉 (MA{CROSSOVER_SHORT_MA}={s_val:.2f} < MA{CROSSOVER_LONG_MA}={l_val:.2f})")
            
            if not all(np.isnan(golden_cross)):
                addplots.append(mpf.make_addplot(golden_cross, type='scatter', markersize=100, marker='^', color='r'))
                
            if not all(np.isnan(death_cross)):
                addplots.append(mpf.make_addplot(death_cross, type='scatter', markersize=100, marker='v', color='g'))

        # 準備跌破均線警告
        if ENABLE_MA_BREAKDOWN_DETECTION:
            close_prices = df['Close'].values
            
            for cfg in MA_BREAKDOWN_CONFIG:
                ma_val = cfg['ma']
                col_name = f'MA{ma_val}'
                if col_name not in ma_data.columns: continue
                
                ma_series = ma_data[col_name].values
                
                breakdown_signals = [np.nan] * len(df)
                found_signal = False
                
                for i in range(1, len(close_prices)):
                    if np.isnan(ma_series[i]) or np.isnan(ma_series[i-1]):
                        continue
                        
                    # 判斷跌破: 昨收 > 昨MA 且 今收 < 今MA
                    if close_prices[i-1] > ma_series[i-1] and close_prices[i] < ma_series[i]:
                        breakdown_signals[i] = df['High'].iloc[i] * 1.05 # 標示在更上方，避免跟黃金交叉重疊
                        print(f"  [警告] {df.index[i].date()} {cfg['label']} (Close={close_prices[i]:.2f} < MA{ma_val}={ma_series[i]:.2f})")
                        found_signal = True
                        
                if found_signal:
                    addplots.append(mpf.make_addplot(breakdown_signals, type='scatter', markersize=80, marker=cfg['marker'], color=cfg['color']))


        # 設定圖表 style
        mc = mpf.make_marketcolors(up='r', down='g', inherit=True)
        s = mpf.make_mpf_style(marketcolors=mc, mavcolors=active_colors)

        # 建立輸出檔名
        filename = f"{symbol}_chart.png"
        
        # 準備繪圖參數
        plot_kwargs = {
            'type': 'candle',
            'mav': tuple(active_mas) if active_mas else None,
            'volume': True,
            'title': f"{symbol} Stock Chart ({TIME_PERIOD})",
            'style': s,
            'savefig': filename
        }
        
        # 加入紅框 (如果有)
        if alines_config:
            plot_kwargs['alines'] = dict(alines=alines_config, colors='r', linewidths=2, alpha=0.5)

        # 加入交叉訊號 (如果有)
        if addplots:
            plot_kwargs['addplot'] = addplots

        # 繪圖
        mpf.plot(df, **plot_kwargs)
        
        print(f"Chart saved to {filename}")

    except Exception as e:
        print(f"Error plotting {symbol}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    for symbol in STOCK_SYMBOLS:
        plot_stock(symbol)
    print("All done!")
