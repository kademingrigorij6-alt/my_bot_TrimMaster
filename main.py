import asyncio
import logging

from aiogram import Dispatcher

from bot_factory import create_bot, verify_bot_connection
from config import load_settings
from database import Database
from handlers import setup_routers
from middlewares import InjectMiddleware


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    settings = load_settings()
    db = Database(settings.database_path)
    await db.init()

    bot = create_bot(settings)
    dp = Dispatcher()
    dp.update.middleware(InjectMiddleware(settings, db))
    dp.include_router(setup_routers())

    if settings.demo_mode:
        logging.warning("ДЕМО-РЕЖИМ: оплата через ЮKassa отключена")

    await verify_bot_connection(bot)
    logging.info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as exc:
        logging.error("%s", exc)
        raise SystemExit(1) from exc
