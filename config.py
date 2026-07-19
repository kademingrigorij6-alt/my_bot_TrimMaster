import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str
    provider_token: str | None
    channel_id: int | None
    course_price_kopecks: int
    admin_ids: tuple[int, ...]
    database_path: str
    receipt_email: str | None
    demo_mode: bool
    proxy_url: str | None
    channel_invite_link: str | None
    support_username: str | None


def _parse_admin_ids(raw: str) -> tuple[int, ...]:
    if not raw.strip():
        return ()
    return tuple(int(item.strip()) for item in raw.split(",") if item.strip())


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name, str(default)).strip().lower()
    return raw in {"1", "true", "yes", "on"}


def load_settings() -> Settings:
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    provider_token = os.getenv("PROVIDER_TOKEN", "").strip() or None
    channel_id_raw = os.getenv("CHANNEL_ID", "").strip()
    price_raw = os.getenv("COURSE_PRICE_KOPECKS", "590000").strip()
    receipt_email = os.getenv("RECEIPT_EMAIL", "").strip() or None
    demo_mode = _env_bool("DEMO_MODE")
    proxy_url = os.getenv("PROXY_URL", "").strip() or None
    channel_invite_link = os.getenv("CHANNEL_INVITE_LINK", "").strip() or None
    support_username = os.getenv("SUPPORT_USERNAME", "").strip().lstrip("@") or None

    if not bot_token:
        raise ValueError("BOT_TOKEN не задан в .env")

    if not demo_mode:
        if not provider_token:
            raise ValueError("PROVIDER_TOKEN не задан в .env — подключите ЮKassa через @BotFather")
        if not channel_id_raw and not channel_invite_link:
            raise ValueError("Укажите CHANNEL_INVITE_LINK или CHANNEL_ID в .env")
        if not receipt_email:
            raise ValueError("RECEIPT_EMAIL не задан в .env — нужен для чека по 54-ФЗ")

    return Settings(
        bot_token=bot_token,
        provider_token=provider_token,
        channel_id=int(channel_id_raw) if channel_id_raw else None,
        course_price_kopecks=int(price_raw),
        admin_ids=_parse_admin_ids(os.getenv("ADMIN_IDS", "")),
        database_path=os.getenv("DATABASE_PATH", "data/bot.db"),
        receipt_email=receipt_email,
        demo_mode=demo_mode,
        proxy_url=proxy_url,
        channel_invite_link=channel_invite_link,
        support_username=support_username,
    )
