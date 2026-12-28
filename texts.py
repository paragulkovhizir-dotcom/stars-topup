OWNER = "@manage_omut"
TIMEOUT = 300

TX = {
    "ru": {
        "w": "⭕ <b>Добро пожаловать в официального бота OmutopDLC</b>\n\n🪄 Этот бот поможет тебе в приобретении лучшего DLC от Omutop!\n\n⬇️ Для управления ботом используйте кнопки в этом сообщении.",
        "buy": "🔑 Приобрести ключ",
        "prof": "📱 Мой профиль",
        "lnk": "🔗 Полезные ссылки",
        "back": "⬅️ Назад",
        "cp": "Выбери способ установки SO2:",
        "lb": f"🔗 <b>Полезные ссылки</b>\n\n✔️ Актуальные ссылки Omutop:\n\n• Новости: @OmutopDLC\n• Бот: @OmutopDLCBot\n• Обратная связь: {OWNER}",
        "hist": "🛍 Мои покупки",
        "lbtn": "🌐 Поменять язык",
        "lt": "🌐 <b>Выберите язык / Choose language</b>",
        "eh": "🛍 <b>Мои покупки</b>\n\nУ вас пока нет оплаченных покупок.",
        "hh": "🛍 <b>Мои покупки</b>\n\n",
        "cb": "✅ Подтвердить оплату • {s} ⭐",
        "pb": "Оплатить {s} ⭐",
        "note": "Счёт действует 5 минут (до {until} МСК)",
        "exp": "Время на оплату (5 минут) истекло, счёт сгорел.",
        "inv_desc": "{p} • {lb} • {s} Stars. Действует 5 минут (до {until} МСК), после чего сгорит.",
        "conf": (
            "🧾 <b>Подтверждение оплаты</b>\n\n"
            "• Товар: <b>{p}</b>\n"
            "• Срок: <b>{lb}</b>\n"
            "• К оплате: <b>{s} ⭐</b>\n"
            "• Срок действия счёта: <b>5 минут</b> (ориентировочно до <b>{until} МСК</b>)\n"
            "• Если не оплатить за это время, счёт автоматически сгорит и удалится."
        ),
        "paid": f"✅ <b>Оплата товара прошла успешно!</b>\n\n• Товар: <b>{{p}}</b>\n• Срок: <b>{{lb}}</b>\n• Оплачено: <b>{{s}} ⭐</b>\n\n📩 Для получения ключа и файлов напиши: {OWNER}",
    },
    "en": {
        "w": "⭕ <b>Welcome to the official OmutopDLC bot</b>\n\n🪄 This bot helps you purchase the best DLC from Omutop!\n\n⬇️ Use the buttons below to navigate.",
        "buy": "🔑 Buy key",
        "prof": "📱 My profile",
        "lnk": "🔗 Useful links",
        "back": "⬅️ Back",
        "cp": "Choose SO2 install method:",
        "lb": f"🔗 <b>Useful links</b>\n\n✔️ Official Omutop links:\n\n• News: @OmutopDLC\n• Bot: @OmutopDLCBot\n• Support: {OWNER}",
        "hist": "🛍 My purchases",
        "lbtn": "🌐 Change language",
        "lt": "🌐 <b>Choose language / Выберите язык</b>",
        "eh": "🛍 <b>My purchases</b>\n\nYou have no completed purchases yet.",
        "hh": "🛍 <b>My purchases</b>\n\n",
        "cb": "✅ Confirm payment • {s} ⭐",
        "pb": "Pay {s} ⭐",
        "note": "Valid for 5 min (until {until} MSK)",
        "exp": "Payment time (5 minutes) expired, invoice cancelled.",
        "inv_desc": "{p} • {lb} • {s} Stars. Valid for 5 minutes (until {until} MSK), then expires.",
        "conf": (
            "🧾 <b>Payment confirmation</b>\n\n"
            "• Product: <b>{p}</b>\n"
            "• Plan: <b>{lb}</b>\n"
            "• Total: <b>{s} ⭐</b>\n"
            "• Invoice validity: <b>5 minutes</b> (approx. until <b>{until} MSK</b>)\n"
            "• If unpaid in time, the invoice expires and is deleted automatically."
        ),
        "paid": f"✅ <b>Payment completed!</b>\n\n• Product: <b>{{p}}</b>\n• Plan: <b>{{lb}}</b>\n• Paid: <b>{{s}} ⭐</b>\n\n📩 Contact for key & files: {OWNER}",
    },
}

PLATS = {
    "apk": {
        "ru": ("APK Android - БЕЗ рут прав", "<b>APK Android - БЕЗ рут прав</b>\n\n🔥 Версия 1.2.0 • Android 8-16\n🦄 Без рут прав!\n✅ Google, VK, Facebook\n⭐ Оплата только звёздами"),
        "en": ("APK Android - NO root", "<b>APK Android - NO root</b>\n\n🔥 Version 1.2.0 • Android 8-16\n🦄 No root!\n✅ Google, VK, Facebook\n⭐ Stars only"),
    },
    "ipa": {
        "ru": ("iPA iOS - на все iOS", "<b>iPA iOS - на все iOS</b>\n\n🔥 Версия 1.2.0 • Для всех iOS\n⭐ Оплата только звёздами"),
        "en": ("iPA iOS - all iOS", "<b>iPA iOS - all iOS</b>\n\n🔥 Version 1.2.0 • All iOS\n⭐ Stars only"),
    },
    "pc": {
        "ru": ("PC Emulator - БЕЗ рут прав", "<b>PC Emulator - БЕЗ рут прав</b>\n\n🔥 Версия SO2 для эмулятора ПК\n⭐ Оплата только звёздами"),
        "en": ("PC Emulator - NO root", "<b>PC Emulator - NO root</b>\n\n🔥 SO2 for PC emulator\n⭐ Stars only"),
    },
    "root": {
        "ru": ("Android - нужны рут права", "<b>Android - нужны рут права</b>\n\n🔥 Версия SO2 для Android с root\n⭐ Оплата только звёздами"),
        "en": ("Android - root required", "<b>Android - root required</b>\n\n🔥 SO2 for rooted Android\n⭐ Stars only"),
    },
}

TAR = {
    "week": ("Неделя", "1 week", 150),
    "month": ("Месяц", "1 month", 350),
    "3months": ("3 месяца", "3 months", 600),
    "forever": ("Навсегда", "Lifetime", 800),
}
