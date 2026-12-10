import asyncio
import logging

from aiogram import Bot, Dispatcher

from bot.config import load_config
from bot.db import init_db
from bot.handlers import orders_router


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    config = load_config()

    init_db()
    bot = Bot(token=config.bot_token)
    db = Dispatcher()
    db.include_router(orders_router)

    await db.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())