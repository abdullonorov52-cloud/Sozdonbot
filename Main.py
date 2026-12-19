import os
import sqlite3
from telegram import (
    Update, InlineKeyboardButton,
    InlineKeyboardMarkup, WebAppInfo
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes
)

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = "@matrang_n_011"
GAME_URL = "https://sozdon-game.onrender.com"
DB_PATH = "/data/sozdon.db" if os.path.isdir("/data") else "sozdon.db"

TEXT = {
    "uz": {
        "welcome": "🎉 SO‘ZDON botimizga xush kelibsiz! Bu yerda sizni qiziqarli so‘z o‘yinlari kutmoqda. Zerikmaysiz! 😍❄️",
        "join": "📢 O‘yinni boshlash uchun kanalimizga a’zo bo‘ling.",
        "check": "✅ A’zolikni tekshirish",
        "play": "🎮 O‘yin o‘ynash",
        "not": "❌ Avval kanalga a’zo bo‘ling!",
        "profile": "👤 Profil",
        "points": "🏆 Ballar"
    },
    "tj": {
        "welcome": "🎉 Ба SO‘ZDON хуш омадед! Бозиҳои ҷолиби калима шуморо интизоранд!",
        "join": "📢 Барои оғоз ба канал ҳамроҳ шавед.",
        "check": "✅ Санҷидани обуна",
        "play": "🎮 Бозӣ кардан",
        "not": "❌ Аввал ба канал ҳамроҳ шавед!",
        "profile": "👤 Профил",
        "points": "🏆 Холҳо"
    },
    "ru": {
        "welcome": "🎉 Добро пожаловать в SO‘ZDON! Вас ждут интересные словесные игры!",
        "join": "📢 Подпишитесь на канал, чтобы начать игру.",
        "check": "✅ Проверить подписку",
        "play": "🎮 Играть",
        "not": "❌ Сначала подпишитесь на канал!",
        "profile": "👤 Профиль",
        "points": "🏆 Баллы"
    },
    "en": {
        "welcome": "🎉 Welcome to SO‘ZDON! Interesting word games are waiting for you!",
        "join": "📢 Join our channel to start playing.",
        "check": "✅ Check subscription",
        "play": "🎮 Play",
        "not": "❌ Please join the channel first!",
        "profile": "👤 Profile",
        "points": "🏆 Points"
    }
}


def connect():
    con = sqlite3.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS users(
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            lang TEXT,
            points INTEGER DEFAULT 0
        )
    """)
    return con


def save_user(user_id, name, lang):
    con = connect()
    con.execute("""
        INSERT INTO users(user_id,name,lang)
        VALUES(?,?,?)
        ON CONFLICT(user_id) DO UPDATE SET
        name=excluded.name, lang=excluded.lang
    """, (user_id, name, lang))
    con.commit()
    con.close()


def get_user(user_id):
    con = connect()
    row = con.execute(
        "SELECT name,lang,points FROM users WHERE user_id=?",
        (user_id,)
    ).fetchone()
    con.close()
    return row


def language_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="lang_uz")],
        [InlineKeyboardButton("🇹🇯 Тоҷикӣ", callback_data="lang_tj")],
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")]
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌍 Tilni tanlang / Выберите язык:",
        reply_markup=language_keyboard()
    )


async def show_join(chat_id, lang, context):
    t = TEXT[lang]
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "📢 Kanalga kirish",
            url="https://t.me/matrang_n_011"
        )],
        [InlineKeyboardButton(
            t["check"],
            callback_data="check"
        )]
    ])
    await context.bot.send_message(
        chat_id, t["join"], reply_markup=keyboard
    )


async def is_member(user_id, context):
    try:
        member = await context.bot.get_chat_member(
            CHANNEL, user_id
        )
        return member.status in ("member", "administrator", "creator")
    except Exception:
        return False


async def main_menu(chat_id, lang, context):
    t = TEXT[lang]
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            t["play"],
            web_app=WebAppInfo(url=GAME_URL)
        )],
        [
            InlineKeyboardButton(
                t["profile"], callback_data="profile"
            ),
            InlineKeyboardButton(
                t["points"], callback_data="points"
            )
        ],
        [InlineKeyboardButton(
            "🌐 Tilni o‘zgartirish",
            callback_data="change"
        )]
    ])
    await context.bot.send_message(
        chat_id, t["welcome"], reply_markup=keyboard
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user = query.from_user
    user_id = user.id
    chat_id = query.message.chat_id
    data = query.data

    if data == "change":
        await query.message.reply_text(
            "🌍 Tilni tanlang:",
            reply_markup=language_keyboard()
        )
        return

    if data.startswith("lang_"):
        lang = data.split("_")[1]
        save_user(user_id, user.first_name, lang)
        await show_join(chat_id, lang, context)
        return

    row = get_user(user_id)

    if not row:
        await query.message.reply_text("Avval /start bosing.")
        return

    name, lang, points = row
    t = TEXT[lang]

    if not await is_member(user_id, context):
        await query.message.reply_text(t["not"])
        await show_join(chat_id, lang, context)
        return

    if data == "check":
        await main_menu(chat_id, lang, context)

    elif data == "profile":
        await query.message.reply_text(
            f"👤 {name}\n🌍 {lang.upper()}\n🏆 {points} ball"
        )

    elif data == "points":
        await query.message.reply_text(
            f"🏆 {t['points']}: {points}"
        )


def main():
    connect()

    app = (
        Application.builder()
        .token(TOKEN)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))

    print("SOZDON BOT IS RUNNING!")
    app.run_polling(drop_pending_updates=False)


if __name__ == "__main__":
    main()
