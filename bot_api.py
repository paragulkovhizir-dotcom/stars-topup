TERMS_BTN = {
    "ru": "📄 Пользовательские соглашения",
    "en": "📄 Terms of Service",
}

TERMS_TEXT = {
    "ru": (
        "<b>Пользовательское соглашение OmutopDLC bot</b>\n\n"
        "Дата обновления: 31 декабря 2026 года\n\n"
        "Запуская бота или приобретая ключ, вы соглашаетесь с условиями ниже.\n\n"
        "<b>1. Предмет соглашения</b>\n"
        "Администрация OmutopDLC (@manage_omut) предоставляет доступ к покупке цифровых ключей и их автоматической выдаче в чате после оплаты.\n\n"
        "<b>2. Оплата и выдача</b>\n"
        "Оплата проходит внутри Telegram в валюте Telegram Stars. Ключ выдаётся автоматически после подтверждения платежа и сохраняется в разделе «Мой профиль». "
        "Если Stars списались, а ключ не пришёл за 15 минут — напишите в @manage_omut и укажите Telegram ID и время оплаты.\n\n"
        "<b>3. Возвраты и замена</b>\n"
        "За рабочий цифровой ключ после выдачи возврат не производится, если иное не требуется правилами Telegram или законом. "
        "Если ключ нерабочий или не соответствует описанию — замена или возврат в Telegram Stars при обращении в течение 24 часов.\n\n"
        "<b>4. Данные и правила</b>\n"
        "Сохраняются только Telegram ID, выбранный язык и история покупок. Запрещены попытки обхода оплаты и эксплуатация ошибок."
    ),
    "en": (
        "<b>Terms of Service — OmutopDLC bot</b>\n\n"
        "Last updated: December 31, 2026\n\n"
        "By starting the bot or purchasing a key, you agree to these terms.\n\n"
        "<b>1. Scope</b>\n"
        "OmutopDLC (@manage_omut) provides digital keys delivered automatically in chat after payment.\n\n"
        "<b>2. Payments & Delivery</b>\n"
        "Payments use Telegram Stars. Keys are delivered automatically after confirmation and saved under My Profile. "
        "If Stars were deducted and no key arrived within 15 minutes, message @manage_omut with your Telegram ID and payment time.\n\n"
        "<b>3. Refunds & Replacements</b>\n"
        "Working digital keys are non-refundable after delivery unless required by Telegram rules or applicable law. "
        "Invalid or mismatched keys are replaced or refunded in Telegram Stars if reported within 24 hours.\n\n"
        "<b>4. Data & Rules</b>\n"
        "Only your Telegram ID, language, and purchase history are stored. Payment bypass attempts and bug abuse are prohibited."
    ),
}
def main_kb(uid):
    l = get_lang(uid)
    t = TX[l]
    return kb([
        [InlineKeyboardButton(text=t["buy"], callback_data="m:plat")],
        [InlineKeyboardButton(text=t["prof"], callback_data="m:prof")],
        [InlineKeyboardButton(text=t["lnk"], callback_data="m:lnk")],
        [InlineKeyboardButton(text=TERMS_BTN[l], callback_data="m:terms")],
    ], l)

@dp.callback_query(F.data.in_({"m:home", "m:lnk", "m:terms", "m:prof", "m:hist", "m:lang", "m:plat"}))
async def menus(call: CallbackQuery):
    uid, d = call.from_user.id, call.data
    l = get_lang(uid)
    if d == "m:home":
        await show(call, TX[l]["w"], main_kb(uid))
    elif d == "m:lnk":
        await show(call, TX[l]["lb"], kb([], l, "m:home"))
    elif d == "m:terms":
        await show(call, TERMS_TEXT[l], kb([], l, "m:home"))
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
