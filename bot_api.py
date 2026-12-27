import asyncio
import os
from contextlib import asynccontextmanager

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
)
from fastapi import FastAPI

from db import credit_stars

BOT_TOKEN = os.environ["BOT_TOKEN"]
OWNER_USERNAME = "@manage_omut"
INVOICE_TIMEOUT_SECONDS = 300  # 5 минут

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

PENDING_INVOICES: dict[tuple[int, str, str], tuple[int, asyncio.Task]] = {}

WELCOME_TEXT = (
    "⭕ <b>Добро пожаловать в официального бота OmutopDLC</b>\n\n"
    "🪄 Этот бот поможет тебе в приобретении лучшего DLC от Omutop!\n\n"
    "⬇️ Для управления ботом используйте кнопки в этом сообщении."
)

LINKS_TEXT = (
    "🔗 <b>Полезные ссылки</b>\n\n"
    "✔️ Здесь вы можете получить актуальные ссылки на официальные каналы связи Omutop:\n\n"
    "• Новости: @OmutopDLC\n"
    "• Бот: @OmutopDLCBot\n"
    f"• Обратная связь: {OWNER_USERNAME}"
)

PLATFORM_SELECT_TEXT = "Выбери способ установки SO2:"

PLATFORMS = {
    "apk": {
        "button": "APK Android - БЕЗ рут прав",
        "title": "APK Android - БЕЗ рут прав",
        "text": (
            "<b>APK Android - БЕЗ рут прав</b>\n\n"
            "🔥 Поддержка последней версии игры (1.2.0)\n\n"
            "📱 Данный продукт поддерживает Android устройства версий 8-16\n\n"
            "🦄 Без рут прав!\n\n"
            "🔎 Функционал APK версии можно уточнить у менеджера\n\n"
            "✅ Поддерживаются такие способы входа: Google, VK и Facebook — выбирай любой удобный!\n\n"
            "⭐ Оплата только звёздами\n\n"
            "Выберите срок подписки ниже ⬇️"
        ),
    },
    "ipa": {
        "button": "iPA iOS - на все iOS",
        "title": "iPA iOS - на все iOS",
        "text": (
            "<b>iPA iOS - на все iOS</b>\n\n"
            "🔥 Поддержка последней версии игры (1.2.0)\n\n"
            "📱 Подходит для устройств iOS\n\n"
            "🔎 Функционал iPA версии можно уточнить у менеджера\n\n"
            "⭐ Оплата только звёздами\n\n"
            "Выберите срок подписки ниже ⬇️"
        ),
    },
    "pc": {
        "button": "PC Emulator - БЕЗ рут прав",
        "title": "PC Emulator - БЕЗ рут прав",
        "text": (
            "<b>PC Emulator - БЕЗ рут прав</b>\n\n"
            "🔥 Версия SO2 для запуска через эмулятор на ПК\n\n"
            "🦄 Без рут прав!\n\n"
            "⭐ Оплата только звёздами\n\n"
            "Выберите срок подписки ниже ⬇️"
        ),
    },
    "root": {
        "button": "Android - нужны рут права",
        "title": "Android - нужны рут права",
        "text": (
            "<b>Android - нужны рут права</b>\n\n"
            "🔥 Версия SO2 для Android-устройств с рут-правами\n\n"
            "⭐ Оплата только звёздами\n\n"
            "Выберите срок подписки ниже ⬇️"
        ),
    },
}

TARIFFS = {
    "week": ("Неделя", 150),
    "month": ("Месяц", 350),
    "3months": ("3 месяца", 600),
    "forever": ("Навсегда", 800),
}


def back_row(target: str) -> list[InlineKeyboardButton]:
    return [InlineKeyboardButton(text="⬅️ Назад", callback_data=target)]


def main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔑 Приобрести ключ", callback_data="menu:platforms")],
            [InlineKeyboardButton(text="🔗 Полезные ссылки", callback_data="menu:links")],
        ]
    )


def links_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[back_row("menu:home")])


def platforms_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=info["button"], callback_data=f"plat:{code}")]
        for code, info in PLATFORMS.items()
    ]
    rows.append(back_row("menu:home"))
    return InlineKeyboardMarkup(inline_keyboard=rows)


def tariffs_keyboard(plat: str) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=f"{stars} ⭐ | {label}",
                callback_data=f"confirm:{plat}:{code}",
            )
        ]
        for code, (label, stars) in TARIFFS.items()
    ]
    rows.append(back_row("menu:platforms"))
    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_keyboard(plat: str, code: str, stars: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"✅ Подтвердить оплату • {stars} ⭐",
                    callback_data=f"invoice:{plat}:{code}",
                )
            ],
            back_row(f"plat:{plat}"),
        ]
    )


async def expire_invoice_after_timeout(
    key: tuple[int, str, str],
    chat_id: int,
    message_id: int,
) -> None:
    try:
        await asyncio.sleep(INVOICE_TIMEOUT_SECONDS)
        current = PENDING_INVOICES.get(key)
        if not current or current[0] != message_id:
            return
        PENDING_INVOICES.pop(key, None)
        try:
            await bot.delete_message(chat_id=chat_id, message_id=message_id)
        except Exception:
            pass
    except asyncio.CancelledError:
        pass


async def show_screen(
    call: CallbackQuery,
    text: str,
    reply_markup: InlineKeyboardMarkup,
) -> None:
    if call.message.text is not None:
        await call.message.edit_text(
            text,
            reply_markup=reply_markup,
            parse_mode="HTML",
        )
    else:
        await call.message.answer(
            text,
            reply_markup=reply_markup,
            parse_mode="HTML",
        )
    await call.answer()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        WELCOME_TEXT,
        reply_markup=main_keyboard(),
        parse_mode="HTML",
    )


@dp.callback_query(F.data == "menu:home")
async def cb_home(call: CallbackQuery):
    await show_screen(call, WELCOME_TEXT, main_keyboard())


@dp.callback_query(F.data == "menu:links")
async def cb_links(call: CallbackQuery):
    await show_screen(call, LINKS_TEXT, links_keyboard())


@dp.callback_query(F.data == "menu:platforms")
async def cb_platforms(call: CallbackQuery):
    await show_screen(call, PLATFORM_SELECT_TEXT, platforms_keyboard())


@dp.callback_query(F.data.startswith("plat:"))
async def cb_platform(call: CallbackQuery):
    plat = call.data.split(":", 1)[1]
    if plat not in PLATFORMS:
        await call.answer("Раздел не найден", show_alert=True)
        return
    await show_screen(call, PLATFORMS[plat]["text"], tariffs_keyboard(plat))


@dp.callback_query(F.data.startswith("confirm:"))
async def cb_confirm(call: CallbackQuery):
    _, plat, code = call.data.split(":", 2)
    if plat not in PLATFORMS or code not in TARIFFS:
        await call.answer("Тариф не найден", show_alert=True)
        return
    label, stars = TARIFFS[code]
    text = (
        "🧾 <b>Подтверждение оплаты</b>\n\n"
        f"• Товар: <b>{PLATFORMS[plat]['title']}</b>\n"
        f"• Срок подписки: <b>{label}</b>\n"
        f"• К оплате: <b>{stars} ⭐</b>\n"
        "• Время на оплату: <b>5 минут</b> (после этого счёт сгорит)\n\n"
        "Нажми кнопку ниже, чтобы открыть счёт в Telegram Stars."
    )
    await show_screen(call, text, confirm_keyboard(plat, code, stars))


@dp.callback_query(F.data.startswith("invoice:"))
async def cb_invoice(call: CallbackQuery):
    _, plat, code = call.data.split(":", 2)
    if plat not in PLATFORMS or code not in TARIFFS:
        await call.answer("Тариф не найден", show_alert=True)
        return

    user_id = call.from_user.id
    key = (user_id, plat, code)
    old = PENDING_INVOICES.pop(key, None)
    if old:
        old_msg_id, old_task = old
        old_task.cancel()
        try:
            await bot.delete_message(chat_id=call.message.chat.id, message_id=old_msg_id)
        except Exception:
            pass

    label, stars = TARIFFS[code]
    pay_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"Оплатить {stars} ⭐", pay=True)]
        ]
    )
    invoice_msg = await call.message.answer_invoice(
        title=f"OmutopDLC — {label}",
        description=(
            f"{PLATFORMS[plat]['title']} • подписка «{label}» за {stars} Stars. "
            "Счёт действует 5 минут."
        ),
        payload=f"order:{user_id}:{plat}:{code}",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label=label, amount=stars)],
        reply_markup=pay_kb,
    )
    task = asyncio.create_task(
        expire_invoice_after_timeout(key, call.message.chat.id, invoice_msg.message_id)
    )
    PENDING_INVOICES[key] = (invoice_msg.message_id, task)
    await call.answer("Счёт создан — на оплату 5 минут")


@dp.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery):
    parts = query.invoice_payload.split(":")
    if len(parts) == 4 and parts[0] == "order":
        _, user_id_str, plat, code = parts
        key = (int(user_id_str), plat, code)
        if key not in PENDING_INVOICES:
            await query.answer(
                ok=False,
                error_message="Время на оплату (5 минут) истекло. Создайте новый счёт.",
            )
            return
    await query.answer(ok=True)


@dp.message(F.successful_payment)
async def on_paid(message: Message):
    pay = message.successful_payment
    if pay.currency != "XTR":
        return

    parts = pay.invoice_payload.split(":")
    if len(parts) != 4 or parts[0] != "order":
        return

    _, user_id_str, plat, code = parts
    if plat not in PLATFORMS or code not in TARIFFS:
        return

    key = (int(user_id_str), plat, code)
    pending = PENDING_INVOICES.pop(key, None)
    if pending:
        inv_msg_id, inv_task = pending
        inv_task.cancel()
        try:
