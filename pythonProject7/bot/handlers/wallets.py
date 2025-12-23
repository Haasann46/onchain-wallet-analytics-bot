from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from datetime import datetime
import re

from database.db import cursor, conn
from states import AddWalletState

router = Router()

def is_valid_eth_address(address: str) -> bool:
    return bool(re.match(r"^0x[a-fA-F0-9]{40}$", address))

@router.message(F.text == "/add_wallet")
async def add_wallet(message: Message, state: FSMContext):
    await message.answer("🔗 Отправь Ethereum-адрес кошелька:")
    await state.set_state(AddWalletState.waiting_for_address)

@router.message(F.text == "/cancel")
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Действие отменено")

@router.message(AddWalletState.waiting_for_address)
async def save_wallet(message: Message, state: FSMContext):
    text = message.text.strip()

    # ❗ если это команда — не считаем её адресом
    if text.startswith("/"):
        await message.answer("❗ Сначала отправь Ethereum-адрес кошелька или напиши /cancel")
        return

    if not is_valid_eth_address(text):
        await message.answer("❌ Это не Ethereum-адрес. Попробуй ещё раз.")
        return

    cursor.execute(
        "INSERT INTO wallets (user_id, address, created_at) VALUES (?, ?, ?)",
        (message.from_user.id, text, datetime.now().isoformat())
    )
    conn.commit()

    await message.answer("✅ Кошелёк успешно добавлен!")
    await state.clear()

