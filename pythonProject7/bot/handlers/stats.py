from aiogram import Router, F
from aiogram.types import Message
from datetime import datetime, timedelta
from utils.wallets import get_user_wallet

from database.db import cursor

router = Router()

@router.message(F.text == "/stats")
async def stats(message: Message):
    address = get_user_wallet(message.from_user.id)

    if not address:
        await message.answer(
            "❗ Сначала добавь кошелёк командой /add_wallet"
        )
        return
    since = int((datetime.now() - timedelta(days=3650)).timestamp())

    cursor.execute("""
    SELECT
        direction,
        COUNT(*),
        SUM(amount_eth)
    FROM transactions
    WHERE user_id = ? AND timestamp >= ?
    GROUP BY direction
    """, (message.from_user.id, since))

    rows = cursor.fetchall()

    incoming = outgoing = 0
    in_sum = out_sum = 0

    for direction, count, total in rows:
        if direction == "in":
            incoming = count
            in_sum = total or 0
        else:
            outgoing = count
            out_sum = total or 0

    text = (
        "📊 Аналитика за 7 дней\n\n"
        f"📥 Входящие: {incoming} tx / {in_sum:.4f} ETH\n"
        f"📤 Исходящие: {outgoing} tx / {out_sum:.4f} ETH"
    )

    await message.answer(text)
