from aiogram import Router, F
from aiogram.types import Message

from database.db import cursor, conn
from services.etherscan import get_transactions
from utils.wallets import get_user_wallet

router = Router()

@router.message(F.text == "/last_tx")
async def last_transactions(message: Message):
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

    # 🔴 ВАЖНО: теперь это СЛОВАРЬ
    response = get_transactions(address)

    if response["error"]:
        await message.answer(f"❌ Etherscan: {response['error']}")
        return

    txs = response["result"]

    if not txs:
        await message.answer("❌ Транзакции не найдены")
        return

    text = "📊 Последние транзакции:\n\n"

    for tx in txs:
        eth_value = int(tx["value"]) / 10**18
        direction = "📥 Вход" if tx["to"].lower() == address.lower() else "📤 Выход"

        text += (
            f"{direction}\n"
            f"💰 {eth_value:.4f} ETH\n"
            f"🔗 {tx['hash'][:10]}...\n\n"
        )

        cursor.execute("""
        INSERT OR IGNORE INTO transactions
        (user_id, wallet_address, tx_hash, direction, amount_eth, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            message.from_user.id,
            address,
            tx["hash"],
            "in" if tx["to"].lower() == address.lower() else "out",
            int(tx["value"]) / 10 ** 18,
            int(tx["timeStamp"])
        ))

        conn.commit()

    await message.answer(text)
