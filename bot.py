import time
import requests
import psycopg2
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Database connection configuration using environment variables
DB_CONFIG = {
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT")
}

def get_crypto_mapping(cursor):
    """Fetches cryptocurrency dictionary from the database."""
    cursor.execute("SELECT id, symbol FROM cryptocurrencies;")
    return {symbol: crypto_id for crypto_id, symbol in cursor.fetchall()}

def fetch_prices_from_api(symbols):
    """Fetches prices from Binance API with explicit timeouts."""
    prices = {}
    try:
        url = "https://api.binance.com/api/v3/ticker/price"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            api_prices = {item['symbol']: float(item['price']) for item in data}
            
            for symbol in symbols:
                binance_symbol = f"{symbol}USDT"
                if binance_symbol in api_prices:
                    prices[symbol] = api_prices[binance_symbol]
    except Exception as e:
        print(f"Binance API Error: {e}")
    return prices

def main():
    print("Starting CryptoMonitor bot (Safe Mode)...")
    
    conn = None
    cursor = None

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("Successfully connected to the database.")
    except Exception as e:
        print(f"Initial database connection failed: {e}")
        print("Exiting to prevent crash loop. Check if PostgreSQL is running.")
        return

    while True:
        try:
            if conn.closed != 0:
                print("Database connection lost. Attempting to reconnect...")
                conn = psycopg2.connect(**DB_CONFIG)
                cursor = conn.cursor()
                print("Reconnected successfully.")

            crypto_map = get_crypto_mapping(cursor)
            symbols = list(crypto_map.keys())

            if not symbols:
                print("Warning: No symbols found in cryptocurrencies table.")
            else:
                print("Fetching live prices from Binance...")
                current_prices = fetch_prices_from_api(symbols)
                
                if current_prices:
                    for symbol, price in current_prices.items():
                        crypto_id = crypto_map[symbol]
                        cursor.execute(
                            "INSERT INTO prices (crypto_id, price) VALUES (%s, %s);",
                            (crypto_id, price)
                        )
                    conn.commit()
                    print(f"Saved price data for {len(current_prices)} assets.")
                else:
                    print("No data matches your symbols from Binance API.")

        except psycopg2.OperationalError as db_err:
            print(f"Database error: {db_err}. Will retry in next cycle.")
            try:
                conn.close()
            except:
                pass
        except Exception as general_err:
            print(f"Unexpected bot error: {general_err}")
        
        print("Sleeping for 60 seconds...")
        time.sleep(60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Bot execution stopped by user.")
    sys.exit(0)
