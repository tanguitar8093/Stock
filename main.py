import yfinance as yf
import time
import json
from datetime import datetime

# 內部參數 list, 輸入要監控的股票代號
# You can add or remove stock symbols here
# 設定每個代碼對應的 Alert 值 (當價格 <= 此值時觸發)
# Format: 'SYMBOL': Target_Price
STOCK_ALERTS = {
    'AMZN': 230.0,
    'MSFT': 400.0,
    'TSLA': 400.0,
    'NFLX': 75.0,
    'ADBE': 256.0,
    'ORCL': 150.0,
    'GOOGL': 330.0,
    'PLTR': 145,
    'META': 590.0,
    'TSM': 330,
    'AAPL': 265,
    'VTI': 335
}

ALERT_FILE = 'alerts.json'

def get_stock_prices(alert_config):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"--- Fetching prices at {timestamp} ---")
    
    symbols = list(alert_config.keys())
    # yfinance allows fetching multiple tickers at once
    try:
        tickers = yf.Tickers(' '.join(symbols))
    except Exception as e:
        print(f"Error initializing tickers: {e}")
        return

    check_results = []
    
    for symbol in symbols:
        try:
            target_price = alert_config[symbol]
            ticker = tickers.tickers[symbol]
            
            # Try to get the regular market price, fallback to other fields if not available
            # fast_info is often faster and more reliable for current price
            if hasattr(ticker, 'fast_info'):
                 price = ticker.fast_info.last_price
            else:
                 # Fallback to history for some cases or older yfinance versions
                 data = ticker.history(period="1d")
                 if not data.empty:
                     price = data['Close'].iloc[-1]
                 else:
                     price = None

            if price is not None:
                # Check alert condition: Price <= Target
                is_alert = price <= target_price
                status_icon = "⚠️ ALERT" if is_alert else "OK"
                
                print(f"{symbol}: {price:.2f} (Target: {target_price}) [{status_icon}]")
                
                if is_alert:
                    check_results.append({
                        "symbol": symbol,
                        "current_price": round(price, 2),
                        "target_price": target_price,
                        "timestamp": timestamp,
                        "message": "Price is below or equal to target"
                    })
            else:
                print(f"{symbol}: Failed to fetch price")
                
        except Exception as e:
            print(f"{symbol}: Error - {e}")

    # Generate JSON file with alerts
    try:
        with open(ALERT_FILE, 'w', encoding='utf-8') as f:
            json.dump(check_results, f, indent=4, ensure_ascii=False)
        if check_results:
            print(f"Found {len(check_results)} alerts. Saved to {ALERT_FILE}")
        else:
            print(f"No alerts triggered. Updated {ALERT_FILE} (empty).")
    except Exception as e:
        print(f"Error writing to JSON file: {e}")

    print("-" * 30)

def main():
    print(f"Starting stock monitor with alerts...")
    print(f"Alert Config: {STOCK_ALERTS}")
    print("Press Ctrl+C to stop.")
    
    try:
        while True:
            get_stock_prices(STOCK_ALERTS)
            time.sleep(10)
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")

if __name__ == "__main__":
    main()
