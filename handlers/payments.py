import json
import logging

from aiogram import F, Router
from aiogram.types import CallbackQuery, LabeledPrice, Message, PreCheckoutQuery

from config import Settings
from database import Database
from keyboards import channel_link_keyboard, demo_invoice_keyboard, main_inline_keyboard, menu_keyboard
from texts import (
    CHANNEL_ACCESS_TEXT,
    COURSE_TITLE,
    PAYMENT_INVOICE_DESCRIPTION,
    PAYMENT_SUCCESS_TEXT,
    demo_invoice_text,
)

router = Router()
logger = logging.getLogger(__name__)

COURSE_PAYLOAD = "floor_plinth_course_v1"


def build_receipt_data(settings: Settings) -> str:
    amount_rub = settings.course_price_kopecks / 100
    receipt = {
        "receipt": {
            "items": [
                {
                    "description": COURSE_TITLE[:128],
                    "quantity": "1.00",
                    "amount": {
                        "value": f"{amount_rub:.2f}",
                        "currency": "RUB",
                    },
                    "vat_code": 1,
                    "payment_mode": "full_payment",
                    "payment_subject": "service",
                }
            ],
            "tax_system_code": 1,
        },
        "email": settings.receipt_email,
    }
    return json.dumps(receipt, ensure_ascii=False)


async def send_channel_access(message: Message, settings: Settings) -> None:
    if settings.channel_invite_link:
        await message.answer(
            CHANNEL_ACCESS_TEXT,
            reply_markup=channel_link_keyboard(settings.channel_invite_link),
        )
        return

    if settings.channel_id is not None:
        invite = await message.bot.create_chat_invite_link(
            chat_id=settings.channel_id,
            name=f"course-{message.from_user.id}",
            member_limit=1,
        )
        await message.answer(
            CHANNEL_ACCESS_TEXT,
            reply_markup=channel_link_keyboard(invite.invite_link),
        )
        return

    await message.answer(
        "Ссылка на канал пока не настроена. Напишите в поддержку.",
    )


async def send_buy_course(message: Message, db: Database, settings: Settings) -> None:
    user = message.from_user
    if await db.has_paid(user.id):
        await message.answer(
            "Вы уже оплатили курс. Используйте кнопку «Канал с курсом».",
            reply_markup=menu_keyboard(has_paid=True),
        )
        return

    if settings.demo_mode:
        price_rub = settings.course_price_kopecks // 100
        await message.answer(
            demo_invoice_text(price_rub),
            reply_markup=demo_invoice_keyboard(),
        )
        return

    await message.answer_invoice(
        title=COURSE_TITLE,
        description=PAYMENT_INVOICE_DESCRIPTION,
        payload=COURSE_PAYLOAD,
        provider_token=settings.provider_token,
        currency="RUB",
        prices=[
            LabeledPrice(
                label=COURSE_TITLE,
                amount=settings.course_price_kopecks,
            )
        ],
        provider_data=build_receipt_data(settings),
        need_email=True,
        send_email_to_provider=True,
    )


@router.callback_query(F.data == "buy_course")
async def buy_course(callback: CallbackQuery, db: Database, settings: Settings) -> None:
    await send_buy_course(callback.message, db, settings)
    await callback.answer()


@router.callback_query(F.data == "demo_pay")
async def demo_pay(callback: CallbackQuery, db: Database, settings: Settings) -> None:
    if not settings.demo_mode:
        await callback.answer("Демо-режим выключен.", show_alert=True)
        return

    user = callback.from_user
    await db.save_payment(
        user_id=user.id,
        username=user.username,
        full_name=user.full_name,
        telegram_payment_charge_id=f"demo-{user.id}",
        provider_payment_charge_id=None,
        amount_kopecks=settings.course_price_kopecks,
    )

    await callback.message.answer(PAYMENT_SUCCESS_TEXT)
    await send_channel_access(callback.message, settings)
    await callback.message.answer(
        "Если понадобится снова — используйте /channel или кнопку «Канал с курсом».",
        reply_markup=menu_keyboard(has_paid=True),
    )
    await callback.message.answer(
        "Меню:",
        reply_markup=main_inline_keyboard(has_paid=True),
    )
    await callback.answer("Демо-оплата прошла успешно!")


@router.pre_checkout_query()
async def pre_checkout_handler(pre_checkout_query: PreCheckoutQuery) -> None:
    if pre_checkout_query.invoice_payload != COURSE_PAYLOAD:
        await pre_checkout_query.answer(
            ok=False,
            error_message="Неверный товар. Начните оплату заново через /start.",
        )
        return

    await pre_checkout_query.answer(ok=True)


@router.message(F.successful_payment)
async def successful_payment_handler(
    message: Message,
    db: Database,
    settings: Settings,
) -> None:
    payment = message.successful_payment
    user = message.from_user

    if payment.invoice_payload != COURSE_PAYLOAD:
        logger.warning("Unexpected payload: %s", payment.invoice_payload)
        await message.answer("Оплата получена, но товар не распознан. Напишите администратору.")
        return

    await db.save_payment(
        user_id=user.id,
        username=user.username,
        full_name=user.full_name,
        telegram_payment_charge_id=payment.telegram_payment_charge_id,
        provider_payment_charge_id=payment.provider_payment_charge_id,
        amount_kopecks=payment.total_amount,
    )

    await message.answer(PAYMENT_SUCCESS_TEXT)
    await send_channel_access(message, settings)
    await message.answer(
        "Если понадобится снова — используйте /channel или кнопку «Канал с курсом».",
        reply_markup=menu_keyboard(has_paid=True),
    )
    await message.answer(
        "Меню:",
        reply_markup=main_inline_keyboard(has_paid=True),
    )
