from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import Settings
from database import Database
from handlers.payments import send_buy_course, send_channel_access
from keyboards import (
    BTN_ABOUT,
    BTN_BUY,
    BTN_CHANNEL,
    BTN_MENU,
    BTN_SUPPORT,
    main_inline_keyboard,
    menu_keyboard,
)
from texts import COURSE_DESCRIPTION, DISCOUNT_NOTE, WELCOME_TEXT, support_text

router = Router()


async def send_welcome(message: Message, db: Database) -> None:
    has_paid = await db.has_paid(message.from_user.id)
    await message.answer(
        WELCOME_TEXT,
        reply_markup=menu_keyboard(has_paid=has_paid),
    )
    await message.answer(
        "Выберите действие:",
        reply_markup=main_inline_keyboard(has_paid=has_paid),
    )


async def send_support(message: Message, settings: Settings, db: Database) -> None:
    has_paid = await db.has_paid(message.from_user.id)
    text = support_text(settings.support_username)
    if settings.support_username:
        markup = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="✉️ Написать в поддержку",
                        url=f"https://t.me/{settings.support_username}",
                    )
                ]
            ]
        )
        await message.answer(text, reply_markup=markup)
        return
    await message.answer(text, reply_markup=main_inline_keyboard(has_paid=has_paid))


@router.message(CommandStart())
async def cmd_start(message: Message, db: Database) -> None:
    await send_welcome(message, db)


@router.message(Command("help"))
async def cmd_help(message: Message, db: Database) -> None:
    has_paid = await db.has_paid(message.from_user.id)
    await message.answer(
        "Доступные команды:\n"
        "/start — главное меню\n"
        "/help — справка\n"
        "/channel — ссылка на канал (после оплаты)\n\n"
        "Или используйте кнопки меню внизу экрана.",
        reply_markup=menu_keyboard(has_paid=has_paid),
    )


@router.message(Command("channel"))
async def cmd_channel(message: Message, db: Database, settings: Settings) -> None:
    if not await db.has_paid(message.from_user.id):
        await message.answer(
            "Сначала оплатите курс, затем вы получите доступ к каналу.",
            reply_markup=menu_keyboard(has_paid=False),
        )
        return
    await send_channel_access(message, settings)


@router.message(F.text == BTN_MENU)
@router.message(F.text == "🏠 Меню")
async def menu_home(message: Message, db: Database) -> None:
    await send_welcome(message, db)


@router.message(F.text == BTN_BUY)
async def menu_buy(message: Message, db: Database, settings: Settings) -> None:
    await send_buy_course(message, db, settings)


@router.message(F.text == BTN_ABOUT)
async def menu_about(message: Message, db: Database) -> None:
    has_paid = await db.has_paid(message.from_user.id)
    await message.answer(
        f"{COURSE_DESCRIPTION}\n\n{DISCOUNT_NOTE}",
        reply_markup=main_inline_keyboard(has_paid=has_paid),
    )


@router.message(F.text == BTN_SUPPORT)
async def menu_support(message: Message, settings: Settings, db: Database) -> None:
    await send_support(message, settings, db)


@router.message(F.text == BTN_CHANNEL)
async def menu_channel(message: Message, db: Database, settings: Settings) -> None:
    if not await db.has_paid(message.from_user.id):
        await message.answer(
            "Доступ к каналу открывается после оплаты курса.",
            reply_markup=menu_keyboard(has_paid=False),
        )
        return
    await send_channel_access(message, settings)


@router.callback_query(F.data == "course_info")
async def course_info(callback: CallbackQuery, db: Database) -> None:
    has_paid = await db.has_paid(callback.from_user.id)
    await callback.message.answer(
        f"{COURSE_DESCRIPTION}\n\n{DISCOUNT_NOTE}",
        reply_markup=main_inline_keyboard(has_paid=has_paid),
    )
    await callback.answer()


@router.callback_query(F.data == "support")
async def support_callback(callback: CallbackQuery, settings: Settings, db: Database) -> None:
    await send_support(callback.message, settings, db)
    await callback.answer()


@router.callback_query(F.data == "get_channel_link")
async def get_channel_link(callback: CallbackQuery, db: Database, settings: Settings) -> None:
    if not await db.has_paid(callback.from_user.id):
        await callback.answer("Сначала нужно оплатить курс.", show_alert=True)
        return
    await send_channel_access(callback.message, settings)
    await callback.answer()
