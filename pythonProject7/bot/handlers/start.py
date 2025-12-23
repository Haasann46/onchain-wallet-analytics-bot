from aiogram import Router, F
from aiogram.types import Message

router = Router()

@router.message(F.text == "/start")
async def start(message: Message):
    await message.answer(
        "🤖 OnChain Wallet Analytics Bot\n\n"
        "Я умею:\n"
        "• 🔗 отслеживать Ethereum-кошельки\n"
        "• 📊 считать входящие и исходящие транзакции\n"
        "• 📈 строить графики активности\n\n"
        "• 🔔 автоматически уведомлять о новых транзакциях\n\n"
        "Команды:\n"
        "/add_wallet – добавить кошелёк\n"
        "/last_tx – последние транзакции\n"
        "/stats – аналитика за период\n"
        "/chart – график активности"
    )
