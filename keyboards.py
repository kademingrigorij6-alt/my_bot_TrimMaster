from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

BTN_BUY = "💳 Купить курс"
BTN_ABOUT = "ℹ️ О курсе"
BTN_SUPPORT = "🆘 Поддержка"
BTN_CHANNEL = "📺 Канал с курсом"
BTN_MENU = "🏠 Главное меню"


def menu_keyboard(*, has_paid: bool) -> ReplyKeyboardMarkup:
    rows: list[list[KeyboardButton]] = [
        [KeyboardButton(text=BTN_BUY), KeyboardButton(text=BTN_ABOUT)],
        [KeyboardButton(text=BTN_SUPPORT)],
    ]
    if has_paid:
        rows.insert(0, [KeyboardButton(text=BTN_CHANNEL)])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def main_inline_keyboard(*, has_paid: bool) -> InlineKeyboardMarkup:
    if has_paid:
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=BTN_CHANNEL, callback_data="get_channel_link")],
                [InlineKeyboardButton(text=BTN_SUPPORT, callback_data="support")],
            ]
        )

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=BTN_BUY, callback_data="buy_course")],
            [InlineKeyboardButton(text=BTN_ABOUT, callback_data="course_info")],
            [InlineKeyboardButton(text=BTN_SUPPORT, callback_data="support")],
        ]
    )


def channel_link_keyboard(invite_url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📺 Открыть канал с курсом", url=invite_url)],
        ]
    )


def demo_invoice_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Демо: симулировать оплату", callback_data="demo_pay")],
        ]
    )
