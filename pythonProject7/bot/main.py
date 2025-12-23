import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from services.monitor import monitor_wallets



from handlers import wallets, transactions, stats, chart, start, tokens
from config import BOT_TOKEN


async def main():
    logging.basicConfig(level=logging.INFO)

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # регистрируем роутеры
    dp.include_router(wallets.router)
    dp.include_router(transactions.router)
    dp.include_router(stats.router)
    dp.include_router(chart.router)
    dp.include_router(start.router)
    dp.include_router(tokens.router)

    print("🤖 Бот запущен")

    asyncio.create_task(monitor_wallets(bot))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
