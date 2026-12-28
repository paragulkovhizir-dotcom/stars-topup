import asyncio, os, sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice, Message, PreCheckoutQuery
from fastapi import FastAPI
from db import credit_stars
from texts import PLATS, TAR, TIMEOUT, TX

MSK = timezone(timedelta(hours=3))
bot, dp, PENDING = Bot(os.environ["BOT_TOKEN"]), Dispatcher(), {}
DB = sqlite3.connect("payments.db", check_same_thread=False)
DB.execute("CREATE TABLE IF NOT EXISTS prefs (uid INTEGER PRIMARY KEY, lang TEXT DEFAULT 'ru')")
DB.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, plat TEXT, code TEXT, stars INTEGER, dt TEXT DEFAULT (datetime('now', '+3 hours')))")
DB.commit()

def get_lang(uid):
    r = DB.execute("SELECT lang FROM prefs WHERE uid=?", (uid,)).fetchone()
    return r[0] if r and r[0] in ("ru", "en") else "ru"

def set_lang(uid, lang):
    with DB:
        DB.execute("INSERT INTO prefs (uid, lang) VALUES (?, ?) ON CONFLICT(uid) DO UPDATE SET lang=excluded.lang", (uid, lang))

def add_order(uid, p, c, s):
    with DB:
        DB.execute("INSERT INTO orders (uid, plat, code, stars) VALUES (?, ?, ?, ?)", (uid, p, c, s))

def lbl(c, l):
    return TAR[c][0 if l == "ru" else 1]

def until_msk():
    return (datetime.now(MSK) + timedelta(seconds=TIMEOUT)).strftime("%H:%M:%S")

def kb(rows, l, back=None):
    if back:
        rows.append([InlineKeyboardButton(text=TX[l]["back"], callback_data=back)])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def main_kb(uid):
    l = get_lang(uid)
    t = TX[l]
    return kb([[InlineKeyboardButton(text=t["buy"], callback_data="m:plat")], [InlineKeyboardButton(text=t["prof"], callback_data="m:prof")], [InlineKeyboardButton(text=t["lnk"], callback_data="m:lnk")]], l)

def prof_view(u):
    l = get_lang(u.id)
    nm = f"@{u.username}" if u.username else u.first_name
    cnt = DB.execute("SELECT COUNT(*) FROM orders WHERE uid=?", (u.id,)).fetchone()[0]
    txt = f"🔮 Имя: {nm}\n🛒 Купленных подписок: {cnt} шт.\n💰 Баланс: 0 ⭐\n🧰 Статус: user\n📄 ID аккаунта: <code>{u.id}</code>" if l == "ru" else f"🔮 Name: {nm}\n🛒 Subscriptions bought: {cnt} pcs.\n💰 Balance: 0 ⭐\n🧰 Status: user\n📄 Account ID: <code>{u.id}</code>"
    return txt, kb([[InlineKeyboardButton(text=TX[l]["hist"], callback_data="m:hist")], [InlineKeyboardButton(text=TX[l]["lbtn"], callback_data="m:lang")]], l, "m:home")

async def drop(key, cid):
    old = PENDING.pop(key, None)
    if old:
        old[1].cancel()
        try:
            await bot.delete_message(chat_id=cid, message_id=old[0])
        except Exception:
            pass

async def exp_job(key, cid, mid):
    try:
        await asyncio.sleep(TIMEOUT)
        if PENDING.get(key, (None,))[0] == mid:
            PENDING.pop(key, None)
            try:
                await bot.delete_message(chat_id=cid, message_id=mid)
            except Exception:
                pass
    except asyncio.CancelledError:
        pass

async def show(call, text, markup):
    await (call.message.edit_text(text, reply_markup=markup, parse_mode="HTML") if call.message.text else call.message.answer(text, reply_markup=markup, parse_mode="HTML"))
    await call.answer()

@dp.message(CommandStart())
async def start(m: Message):
    await m.answer(TX[get_lang(m.from_user.id)]["w"], reply_markup=main_kb(m.from_user.id), parse_mode="HTML")

@dp.callback_query(F.data.in_({"m:home", "m:lnk", "m:prof", "m:hist", "m:lang", "m:plat"}))
async def menus(call: CallbackQuery):
    uid, d = call.from_user.id, call.data
    l = get_lang(uid)
    if d == "m:home":
        await show(call, TX[l]["w"], main_kb(uid))
    elif d == "m:lnk":
        await show(call, TX[l]["lb"], kb([], l, "m:home"))
    elif d == "m:prof":
        await show(call, *prof_view(call.from_user))
    elif d == "m:hist":
        rs = DB.execute("SELECT plat, code, stars, dt FROM orders WHERE uid=? ORDER BY id DESC LIMIT 15", (uid,)).fetchall()
        txt = TX[l]["hh"] + "\n".join(f"• <b>{PLATS[p][l][0]}</b> — {lbl(c, l)} • {s} ⭐ ({dt[:16]})" for p, c, s, dt in rs if p in PLATS and c in TAR) if rs else TX[l]["eh"]
        await show(call, txt, kb([], l, "m:prof"))
    elif d == "m:lang":
        await show(call, TX[l]["lt"], kb([[InlineKeyboardButton(text="🇷🇺 Русский", callback_data="sl:ru")], [InlineKeyboardButton(text="🇬🇧 English", callback_data="sl:en")]], l, "m:prof"))
    elif d == "m:plat":
        await show(call, TX[l]["cp"], kb([[InlineKeyboardButton(text=v[l][0], callback_data=f"p:{k}")] for k, v in PLATS.items()], l, "m:home"))

@dp.callback_query(F.data.startswith(("sl:", "p:", "c:", "i:")))
async def actions(call: CallbackQuery):
    uid, l, parts = call.from_user.id, get_lang(call.from_user.id), call.data.split(":")
    if parts[0] == "sl":
        set_lang(uid, parts[1])
        await show(call, *prof_view(call.from_user))
    elif parts[0] == "p":
        p = parts[1]
        await show(call, PLATS[p][l][1], kb([[InlineKeyboardButton(text=f"{v[2]} ⭐ | {lbl(c, l)}", callback_data=f"c:{p}:{c}")] for c, v in TAR.items()], l, "m:plat"))
    elif parts[0] == "c":
        _, p, c = parts
        s, lb, until = TAR[c][2], lbl(c, l), until_msk()
        await show(call, TX[l]["conf"].format(p=PLATS[p][l][0], lb=lb, s=s, until=until), kb([[InlineKeyboardButton(text=TX[l]["cb"].format(s=s), callback_data=f"i:{p}:{c}")]], l, f"p:{p}"))
        elif parts[0] == "i":
        await call.answer()
        _, p, c = parts
        key, s, lb, until = (uid, p, c), TAR[c][2], lbl(c, l), until_msk()
        await drop(key, call.message.chat.id)
        desc_tpl = TX[l].get("inv_desc", "{p} • {lb} • {s} Stars ({until} MSK)")
        desc = desc_tpl.format(p=PLATS[p][l][0], lb=lb, s=s, until=until)[:255]
        try:
            m = await call.message.answer_invoice(
                title=f"OmutopDLC — {lb}",
                description=desc,
                payload=f"ord:{uid}:{p}:{c}",
                provider_token="",
                currency="XTR",
                prices=[LabeledPrice(label=lb, amount=s)],
                reply_markup=kb([[InlineKeyboardButton(text=TX[l]["pb"].format(s=s), pay=True)]], l),
            )
            PENDING[key] = (m.message_id, asyncio.create_task(exp_job(key, call.message.chat.id, m.message_id)))
        except Exception as e:
            await call.message.answer(f"Ошибка счёта: <code>{e}</code>", parse_mode="HTML")

    

@dp.pre_checkout_query()
async def pre_check(q: PreCheckoutQuery):
    ps = q.invoice_payload.split(":")
    await q.answer(ok=(len(ps) != 4 or (int(ps[1]), ps[2], ps[3]) in PENDING), error_message=TX[get_lang(q.from_user.id)]["exp"])

@dp.message(F.successful_payment)
async def paid(m: Message):
    pay = m.successful_payment
    if pay.currency != "XTR":
        return
    _, us, p, c = pay.invoice_payload.split(":")
    uid, s = int(us), TAR[c][2]
    await drop((uid, p, c), m.chat.id)
    if not credit_stars(uid, s, pay.telegram_payment_charge_id):
        return
    add_order(uid, p, c, s)
    l = get_lang(uid)
    await m.answer(TX[l]["paid"].format(p=PLATS[p][l][0], lb=lbl(c, l), s=s), reply_markup=main_kb(uid), parse_mode="HTML")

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
