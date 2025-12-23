import sqlite3

conn = sqlite3.connect("wallets.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS wallets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    address TEXT,
    created_at TEXT
)
""")

conn.commit()

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    wallet_address TEXT,
    tx_hash TEXT UNIQUE,
    direction TEXT,
    amount_eth REAL,
    timestamp INTEGER
)
""")

conn.commit()

cursor.execute("""
CREATE TABLE IF NOT EXISTS token_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    wallet_address TEXT,
    tx_hash TEXT,
    token_symbol TEXT,
    direction TEXT,
    amount REAL,
    timestamp INTEGER
)
""")

conn.commit()
