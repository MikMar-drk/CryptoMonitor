# CryptoMonitor Bot

A automated Python bot that fetches live cryptocurrency prices from the Binance API and stores them 24/7 in a PostgreSQL database. The application runs as a background service on an Oracle Cloud (Ubuntu) instance.

## Tech Stack
* **Language:** Python 3
* **Database:** PostgreSQL
* **Process Manager:** PM2
* **Cloud Provider:** Oracle Cloud Infrastructure (OCI)
* **Libraries:** `requests`, `psycopg2`, `python-dotenv`

## Project Structure
* `bot.py` - Core application logic with error handling, API polling, and database persistence.
* `schema.sql` - Database schema defining the `cryptocurrencies` and `prices` tables.
* `.gitignore` - Prevents sensitive configuration files (like `.env`) from being leaked.

## Setup Instructions
1. Clone the repository.
2. Initialize the database using `schema.sql`.
3. Create a `.env` file with your PostgreSQL credentials (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, etc.).
4. Run the bot using PM2: `pm2 start bot.py --name "crypto-bot" --interpreter python3`.
