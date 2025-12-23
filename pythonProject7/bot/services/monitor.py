import asyncio
from aiogram import Bot

from database.db import cursor, conn
from services.etherscan import get_transactions, get_token_transactions


async def monitor_wallets(bot: Bot):
    while True:
        cursor.execute("SELECT user_id, address FROM wallets")
        wallets = cursor.fetchall()

        for user_id, address in wallets:
            # --- ETH transactions ---
            eth_response = get_transactions(address, limit=1)

            if not eth_response["error"]:
                for tx in eth_response["result"]:
                    cursor.execute(
                        "SELECT 1 FROM transactions WHERE tx_hash = ?",
                        (tx["hash"],)
                    )
                    exists = cursor.fetchone()

                    if not exists:
                        amount = int(tx["value"]) / 10**18
                        direction = "📥 Вход" if tx["to"].lower() == address.lower() else "📤 Выход"

                        await bot.send_message(
                            user_id,
                            f"🚨 Новая ETH-транзакция!\n\n"
                            f"{direction}\n"
                            f"💰 {amount:.4f} ETH\n"
                            f"🔗 {tx['hash'][:10]}..."
                        )

                        cursor.execute("""
                        INSERT OR IGNORE INTO transactions
                        (user_id, wallet_address, tx_hash, direction, amount_eth, timestamp)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """, (
                            user_id,
                            address,
                            tx["hash"],
                            "in" if tx["to"].lower() == address.lower() else "out",
                            amount,
                            int(tx["timeStamp"])
                        ))
                        conn.commit()

            # --- TOKEN transactions ---
            token_response = get_token_transactions(address, limit=1)

            if not token_response["error"]:
                for tx in token_response["result"]:
                    cursor.execute(
                        "SELECT 1 FROM token_transactions WHERE tx_hash = ?",
                        (tx["hash"],)
                    )
                    exists = cursor.fetchone()

                    if not exists:
                        decimals = int(tx["tokenDecimal"])
                        amount = int(tx["value"]) / (10 ** decimals)
                        direction = "📥 Вход" if tx["to"].lower() == address.lower() else "📤 Выход"

                        await bot.send_message(
                            user_id,
                            f"🚨 Новая токен-транзакция!\n\n"
                            f"{direction}\n"
                            f"🪙 {tx['tokenSymbol']} — {amount:.4f}\n"
                            f"🔗 {tx['hash'][:10]}..."
                        )

                        cursor.execute("""
                        INSERT OR IGNORE INTO token_transactions
                        (user_id, wallet_address, tx_hash, token_symbol, direction, amount, timestamp)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (
                            user_id,
                            address,
                            tx["hash"],
                            tx["tokenSymbol"],
                            "in" if tx["to"].lower() == address.lower() else "out",
                            amount,
                            int(tx["timeStamp"])
                        ))
                        conn.commit()

        # ⏱ ждём 2 минуты
        await asyncio.sleep(120)
