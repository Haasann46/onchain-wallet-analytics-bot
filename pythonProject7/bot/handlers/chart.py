from aiogram import Router, F
from aiogram.types import Message
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from aiogram.types import FSInputFile
from utils.wallets import get_user_wallet

from database.db import cursor

router = Router()

@router.message(F.text == "/chart")
async def chart(message: Message):
    address = get_user_wallet(message.from_user.id)

    if not address:
        await message.answer(
            "❗ Сначала добавь кошелёк командой /add_wallet"
        )
        return
    days = 7
    since = int((datetime.now() - timedelta(days=days)).timestamp())

    cursor.execute("""
    SELECT
        date(timestamp, 'unixepoch') as day,
        COUNT(*)
    FROM transactions
    WHERE user_id = ? AND timestamp >= ?
    GROUP BY day
    ORDER BY day
    """, (message.from_user.id, since))

    rows = cursor.fetchall()

    if not rows:
        await message.answer("📉 Нет данных для построения графика")
        return

    dates = [row[0] for row in rows]
    counts = [row[1] for row in rows]

    # 📊 строим график
    plt.figure()
    plt.plot(dates, counts, marker='o')
    plt.title("Активность транзакций за 7 дней")
    plt.xlabel("Дата")
    plt.ylabel("Количество транзакций")
    plt.grid(True)
    plt.tight_layout()

    file_path = "chart.png"
    plt.savefig(file_path)
    plt.close()

    photo = FSInputFile(file_path)
    await message.answer_photo(photo=photo)

