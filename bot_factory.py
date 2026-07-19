import logging

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramNetworkError

from config import Settings

logger = logging.getLogger(__name__)

PROXY_HELP = (
    "Не удалось подключиться к Telegram (api.telegram.org).\n\n"
    "Что сделать:\n"
    "1. Включите VPN на компьютере\n"
    "2. Узнайте адрес локального прокси VPN (часто 127.0.0.1:7890 или 127.0.0.1:10808)\n"
    "3. Добавьте в .env строку, например:\n"
    "   PROXY_URL=http://127.0.0.1:7890\n"
    "   или\n"
    "   PROXY_URL=socks5://127.0.0.1:10808"
)


def create_bot(settings: Settings) -> Bot:
    session = AiohttpSession(proxy=settings.proxy_url) if settings.proxy_url else None
    bot = Bot(
        token=settings.bot_token,
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    if settings.proxy_url:
        logger.info("Используется прокси: %s", settings.proxy_url)
    return bot


async def verify_bot_connection(bot: Bot) -> None:
    try:
        me = await bot.get_me()
        logger.info("Подключено к Telegram: @%s", me.username)
    except TelegramNetworkError as exc:
        raise RuntimeError(f"{PROXY_HELP}\n\nТехническая ошибка: {exc}") from exc
