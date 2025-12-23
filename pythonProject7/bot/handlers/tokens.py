from aiogram import Router, F
from aiogram.types import Message

from database.db import cursor, conn
from services.etherscan import get_token_transactions
from utils.wallets import get_user_wallet

router = Router()

@router.message(F.text == "/tokens")
async def tokens(message: Message):
    address = get_user_wallet(message.from_user.id)

    if not address:
        await message.answer(
            "❗ Сначала добавь кошелёк командой /add_wallet"
        )
        return
    cursor.execute(
        "SELECT address FROM wallets WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (message.from_user.id,)
    )
    row = cursor.fetchone()

    if not row:
        await message.answer("❌ У тебя нет добавленных кошельков")
        return

    address = row[0]
    response = get_token_transactions(address)

    if response["error"]:
        await message.answer(f"❌ Etherscan: {response['error']}")
        return

    txs = response["result"]

    if not txs:
        await message.answer("❌ Токен-транзакции не найдены")
        return

    text = "🪙 Последние токен-транзакции:\n\n"

    for tx in txs:
        decimals = int(tx["tokenDecimal"])
        amount = int(tx["value"]) / (10 ** decimals)
        direction = "📥 Вход" if tx["to"].lower() == address.lower() else "📤 Выход"

        text += (
            f"{direction}\n"
            f"🪙 {tx['tokenSymbol']} — {amount:.4f}\n"
            f"🔗 {tx['hash'][:10]}...\n\n"
        )

        cursor.execute("""
        INSERT OR IGNORE INTO token_transactions
        (user_id, wallet_address, tx_hash, token_symbol, direction, amount, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            message.from_user.id,
            address,
            tx["hash"],
            tx["tokenSymbol"],
            "in" if tx["to"].lower() == address.lower() else "out",
            amount,
            int(tx["timeStamp"])
        ))

    conn.commit()
    await message.answer(text)
