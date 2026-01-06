import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from core.handlers import setup_routers  # <-- SHU QATORNI TO'G'RILANG
from core.database import init_db


async def main():
    # Logging sozlamalari
    logging.basicConfig(level=logging.INFO)

    # Ma'lumotlar bazasini ishga tushirish
    init_db()

    # Bot va Dispatcher
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Routerlarni ulash
    dp.include_router(setup_routers())  # <-- SHU YERDA setup_routers() ISHLATILADI

    print("Bot ishga tushdi: Start polling...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to'xtatildi")