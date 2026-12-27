import asyncio
import os
from contextlib import asynccontextmanager

from aiogram import Bot, Dispatcher, F
from aiogram.types import LabeledPrice, Message, PreCheckoutQuery
from aiogram.utils.web_app import safe_parse_webapp_init_data
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from db import credit_stars, get_balance

BOT_TOKEN = os.environ["BOT_TOKEN"]
bot = Bot(BOT_TOKEN)
dp = Dispatcher()


@dp.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery):
    await query.answer(ok=True)


@dp.message(F.successful_payment)
async def on_paid(message: Message):
    pay = message.successful_payment
    if pay.currency != "XTR":
        return
    _, user_id_str, stars_str = pay.invoice_payload.split(":")
    credit_stars(int(user_id_str), int(stars_str), pay.telegram_payment_charge_id)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(
        dp.start_polling(bot, handle_signals=False)
    )
    try:
        yield
    finally:
        task.cancel()
        await bot.session.close()


app = FastAPI(lifespan=lifespan)


class InvoiceRequest(BaseModel):
    amount: int
    initData: str


@app.post("/api/stars-invoice")
async def create_stars_invoice(data: InvoiceRequest):
    if not (1 <= data.amount <= 10_000):
        raise HTTPException(status_code=400, detail="Допустимо от 1 до 10 000 Stars")
    try:
        web_data = safe_parse_webapp_init_data(token=BOT_TOKEN, init_data=data.initData)
    except ValueError:
        raise HTTPException(status_code=403, detail="Неверная подпись initData")

    user_id = web_data.user.id
    link = await bot.create_invoice_link(
        title=f"Пополнение {data.amount} Stars",
        description=f"Пополнение {data.amount} Stars за {data.amount} звёзд",
        payload=f"topup:{user_id}:{data.amount}",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label="Stars", amount=data.amount)],
    )
    return {"invoiceLink": link}


@app.get("/api/balance")
async def read_balance(initData: str):
    try:
        web_data = safe_parse_webapp_init_data(token=BOT_TOKEN, init_data=initData)
    except ValueError:
        raise HTTPException(status_code=403, detail="Неверная подпись initData")
    return {"balance": get_balance(web_data.user.id)}


app.mount("/", StaticFiles(directory="webapp", html=True), name="webapp")
