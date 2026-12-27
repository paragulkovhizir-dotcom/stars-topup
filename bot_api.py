import asyncio
import os
from contextlib import asynccontextmanager
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup,
    LabeledPrice, Message, PreCheckoutQuery,
)
from fastapi import FastAPI
from db import credit_stars

BOT_TOKEN = os.environ["BOT_TOKEN"]
OWNER = "@manage_omut"
TIMEOUT = 300
bot = Bot(BOT_TOKEN)
dp = Dispatcher()
PENDING = {}

WELCOME = (
    "⭕ <b>Добро пожаловать в официального бота OmutopDLC</b>\n\n"
    "🪄 Этот бот поможет тебе в приобретении лучшего DLC от Omutop!\n\n"
    "⬇️ Для управления ботом используйте кнопки в этом сообщении."
)
LINKS = (
    "🔗 <b>Полезные ссылки</b>\n\n"
    "✔️ Здесь вы можете получить актуальные ссылки на официальные каналы связи Omutop:\n\n"
    f"• Новости: @OmutopDLC\n• Бот: @OmutopDLCBot\n• Обратная связь: {OWNER}"
)
PLATFORMS = {
    "apk": (
        "APK Android - БЕЗ рут прав",
        "<b>APK Android - БЕЗ рут прав</b>\n\n"
        "🔥 Поддержка последней версии игры (1.2.0)\n"
        "📱 Поддерживает Android версий 8-16\n🦄 Без рут прав!\n"
        "🔎 Функционал APK версии можно уточнить у менеджера\n"
        "✅ Вход: Google, VK и Facebook\n"
        "⭐ Оплата только звёздами\n\nВыберите срок подписки ниже ⬇️",
    ),
    "ipa": (
        "iPA iOS - на все iOS",
        "<b>iPA iOS - на все iOS</b>\n\n"
        "🔥 Поддержка последней версии игры (1.2.0)\n"
        "📱 Подходит для устройств iOS\n"
        "🔎 Функционал iPA версии можно уточнить у менеджера\n"
        "⭐ Оплата только звёздами\n\nВыберите срок подписки ниже ⬇️",
    ),
    "pc": (
        "PC Emulator - БЕЗ рут прав",
        "<b>PC Emulator - БЕЗ рут прав</b>\n\n"
        "🔥 Версия SO2 для запуска через эмулятор на ПК\n🦄 Без рут прав!\n"
        "⭐ Оплата только звёздами\n\nВыберите срок подписки ниже ⬇️",
    ),
    "root": (
        "Android - нужны рут права",
        "<b>Android - нужны рут права</b>\n\n"
        "🔥 Версия SO2 для Android-устройств с рут-правами\n"
        "⭐ Оплата только звёздами\n\nВыберите срок подписки ниже ⬇️",
    ),
}
TARIFFS = {
    "week": ("Неделя", 150),
    "month": ("Месяц", 350),
    "3months": ("3 месяца", 600),
    "forever": ("Навсегда", 800),
}

def kb(rows, back=None):
    if back:
        rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data=back)])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def main_kb():
    return kb([
        [InlineKeyboardButton(text="🔑 Приобрести ключ", callback_data="m:plat")],
        [InlineKeyboardButton(text="🔗 Полезные ссылки", callback_data="m:links")],
    ])

async def drop_task(key, chat_id):
    old = PENDING.pop(key, None)
    if old:
        old[1].cancel()
        try:
            await bot.delete_message(chat_id=chat_id, message_id=old[0])
        except Exception:
            pass

async def expire(key, chat_id, msg_id):
    try:
        await asyncio.sleep(TIMEOUT)
        if PENDING.get(key, (None,))[0] == msg_id:
            PENDING.pop(key, None)
            try:
                await bot.delete_message(chat_id=chat_id, message_id=msg_id)
            except Exception:
                pass
    except asyncio.CancelledError:
        pass

async def show(call: CallbackQuery, text: str, markup):
    if call.message.text is not None:
        await call.message.edit_text(text, reply_markup=markup, parse_mode="HTML")
    else:
        await call.message.answer(text, reply_markup=markup, parse_mode="HTML")
    await call.answer()

@dp.message(CommandStart())
async def start(msg: Message):
    await msg.answer(WELCOME, reply_markup=main_kb(), parse_mode="HTML")

@dp.callback_query(F.data == "m:home")
async def home(call: CallbackQuery):
    await show(call, WELCOME, main_kb())

@dp.callback_query(F.data == "m:links")
async def links(call: CallbackQuery):
    await show(call, LINKS, kb([], "m:home"))

@dp.callback_query(F.data == "m:plat")
async def plat_list(call: CallbackQuery):
    rows = [[InlineKeyboardButton(text=v[0], callback_data=f"p:{k}")] for k, v in PLATFORMS.items()]
    await show(call, "Выбери способ установки SO2:", kb(rows, "m:home"))

@dp.callback_query(F.data.startswith("p:"))
async def plat_view(call: CallbackQuery):
    p = call.data[2:]
    rows = [[InlineKeyboardButton(text=f"{s} ⭐ | {lbl}", callback_data=f"c:{p}:{c}")] for c, (lbl, s) in TARIFFS.items()]
    await show(call, PLATFORMS[p][1], kb(rows, "m:plat"))

@dp.callback_query(F.data.startswith("c:"))
async def confirm(call: CallbackQuery):
    _, p, c = call.data.split(":")
    lbl, s = TARIFFS[c]
    txt = (
        f"🧾 <b>Подтверждение оплаты</b>\n\n• Товар: <b>{PLATFORMS[p][0]}</b>\n"
        f"• Срок: <b>{lbl}</b>\n• К оплате: <b>{s} ⭐</b>\n"
        "• Время на оплату: <b>5 минут</b> (после этого счёт сгорит)"
    )
    rows = [[InlineKeyboardButton(text=f"✅ Подтвердить оплату • {s} ⭐", callback_data=f"i:{p}:{c}")]]
    await show(call, txt, kb(rows, f"p:{p}"))

@dp.callback_query(F.data.startswith("i:"))
async def send_inv(call: CallbackQuery):
    _, p, c = call.data.split(":")
    uid, key = call.from_user.id, (call.from_user.id, p, c)
    await drop_task(key, call.message.chat.id)
    lbl, s = TARIFFS[c]
    m = await call.message.answer_invoice(
        title=f"OmutopDLC — {lbl}",
        description=f"{PLATFORMS[p][0]} • {lbl} за {s} Stars. Действует 5 минут.",
        payload=f"ord:{uid}:{p}:{c}",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label=lbl, amount=s)],
        reply_markup=kb([[InlineKeyboardButton(text=f"Оплатить {s} ⭐", pay=True)]]),
    )
    PENDING[key] = (m.message_id, asyncio.create_task(expire(key, call.message.chat.id, m.message_id)))
    await call.answer("На оплату 5 минут")

@dp.pre_checkout_query()
async def pre_check(q: PreCheckoutQuery):
    parts = q.invoice_payload.split(":")
    if len(parts) == 4 and (int(parts[1]), parts[2], parts[3]) not in PENDING:
        await q.answer(ok=False, error_message="Время на оплату (5 минут) истекло.")
        return
    await q.answer(ok=True)

@dp.message(F.successful_payment)
async def paid(msg: Message):
    pay = msg.successful_payment
    if pay.currency != "XTR":
        return
    _, uid, p, c = pay.invoice_payload.split(":")
    await drop_task((int(uid), p, c), msg.chat.id)
    lbl, s = TARIFFS[c]
    if not credit_stars(int(uid), s, pay.telegram_payment_charge_id):
        return
    txt = (
        f"✅ <b>Оплата товара прошла успешно!</b>\n\n• Товар: <b>{PLATFORMS[p][0]}</b>\n"
        f"• Срок: <b>{lbl}</b>\n• Оплачено: <b>{s} ⭐</b>\n\n"
        f"📩 Для получения ключа и файлов напиши: {OWNER}"
    )
    await msg.answer(txt, reply_markup=main_kb(), parse_mode="HTML")

@asynccontextmanager
async def lifespan(app: FastAPI):
    await bot.delete_webhook(drop_pending_updates=False)
    t = asyncio.create_task(dp.start_polling(bot, handle_signals=False, allowed_updates=["message", "callback_query", "pre_checkout_query"]))
    yield
    for _, pt in PENDING.values():
        pt.cancel()
    t.cancel()
    await bot.session.close()

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def health():
    return {"status": "ok"}
