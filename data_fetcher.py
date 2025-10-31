import requests
import pandas as pd
from datetime import datetime
import os

def fetch_bybit_data(symbol='BTCUSDT', timeframe='1h', limit=1000, use_local_csv=False, csv_path='dummy_btc_data.csv'):
    """
    Fetches historical OHLCV data. Can fetch from ByBit's v5 API
    or load from a local CSV file for development/testing.

    :param symbol: Trading pair symbol (e.g., 'BTCUSDT')
    :param timeframe: Chart timeframe (e.g., '1h', '4h')
    :param limit: Number of candles to fetch
    :param use_local_csv: If True, load data from csv_path instead of API
    :param csv_path: Path to the local CSV file
    :return: pandas.DataFrame with OHLCV data
    """
    if use_local_csv:
        print(f"Loading data from local CSV file: {csv_path}")
        if not os.path.exists(csv_path):
            print(f"Error: CSV file not found at {csv_path}")
            return None
        df = pd.read_csv(csv_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        # Ensure column names match what the backtester expects
        df.rename(columns={
            'Open': 'Open', 'High': 'High', 'Low': 'Low', 'Close': 'Close', 'Volume': 'Volume'
        }, inplace=True)
        return df

    # --- API Fetching Logic ---
    url = "https://api.bytick.com/v5/market/kline"
    timeframe_map = {
        '1m': '1', '5m': '5', '15m': '15', '30m': '30', '1h': '60',
        '2h': '120', '4h': '240', '6h': '360', '12h': '720',
        '1d': 'D', '1w': 'W', '1M': 'M'
    }
    if timeframe not in timeframe_map:
        raise ValueError(f"Unsupported timeframe. Use one of: {list(timeframe_map.keys())}")

    params = {
        'category': 'linear',
        'symbol': symbol,
        'interval': timeframe_map[timeframe],
        'limit': limit
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        if data.get('retCode') != 0 or not data.get('result', {}).get('list'):
            print(f"API Error: {data.get('retMsg', 'Unknown error')}")
            return None

        ohlcv_list = data['result']['list']
        df = pd.DataFrame(ohlcv_list, columns=[
            'timestamp', 'Open', 'High', 'Low', 'Close', 'Volume', 'Turnover'
        ])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
            df[col] = pd.to_numeric(df[col])
        df = df.iloc[::-1]

        return df[['Open', 'High', 'Low', 'Close', 'Volume']]

    except requests.exceptions.RequestException as e:
        print(f"HTTP request error: {e}. You might be in a blocked region.")
        print("Consider using a local CSV file for development.")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

if __name__ == '__main__':
    # --- Example of use ---
    # To test API: btc_data = fetch_bybit_data(symbol='BTCUSDT', timeframe='1h', limit=500, use_local_csv=False)
    # To test with local CSV:
    btc_data = fetch_bybit_data(use_local_csv=True)

    if btc_data is not None and not btc_data.empty:
        print("Data loaded successfully!")
        print("--- First 5 rows ---")
        print(btc_data.head())
        print("\n--- Last 5 rows ---")
        print(btc_data.tail())
        print(f"\nData shape: {btc_data.shape}")
    else:
        print("Failed to load data.")
