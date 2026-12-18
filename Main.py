import os
import json
import logging
import datetime
from zoneinfo import ZoneInfo

from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    WebAppInfo
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@matrang_n_011"
GAME_URL = "https://sozdon-game.onrender.com"
STICKER_ID = os.getenv("STICKER_FILE_ID", "")

DB_FILE = "users.json"
TZ = ZoneInfo("Asia/Tashkent")

TEXT = {
    "uz": {
        "welcome": "🎉 SO‘ZDON botimizga xush kelibsiz!\n\nBu yerda sizni qiziqarli so‘z o‘yinlari kutmoqda. Zerikmaysiz! 😍❄️",
        "join": "📢 O‘yinni boshlash uchun kanalimizga a’zo bo‘ling!",
        "check": "A’zolikni tekshirish",
        "not_joined": "❌ Siz hali kanalga a’zo bo‘lmagansiz.",
        "ready": "✅ A’zolik tasdiqlandi! Endi o‘ynashingiz mumkin.",
        "play": "🎮 O‘yin o‘ynash",
        "daily": "☀️ Salom, {name}! Xayrli kun!\n\n🎮 Bugun ham SO‘ZDON o‘ynaydigan kun! Olg‘a! 🚀"
    },
    "tj": {
        "welcome": "🎉 Ба SO‘ZDON хуш омадед!\n\nДар ин ҷо шуморо бозиҳои шавқовари калима интизоранд. Зиқ намешавед! 😍❄️",
        "join": "📢 Барои оғози бозӣ ба канали мо ҳамроҳ шавед!",
        "check": "Санҷидани обуна",
        "not_joined": "❌ Шумо ҳанӯз ба канал ҳамроҳ нашудаед.",
        "ready": "✅ Обуна тасдиқ шуд! Акнун метавонед бозӣ кунед.",
        "play": "🎮 Бозӣ кардан",
        "daily": "☀️ Салом, {name}! Рӯзи хуш!\n\n🎮 Имрӯз ҳам рӯзи бозии SO‘ZDON аст! Ба пеш! 🚀"
    },
    "ru": {
        "welcome": "🎉 Добро пожаловать в SO‘ZDON!\n\nВас ждут интересные словесные игры. Скучать не придётся! 😍❄️",
        "join": "📢 Чтобы начать игру, подпишитесь на наш канал!",
        "check": "Проверить подписку",
        "not_joined": "❌ Вы ещё не подписались на канал.",
        "ready": "✅ Подписка подтверждена! Теперь можно играть.",
        "play": "🎮 Играть",
        "daily": "☀️ Привет, {name}! Хорошего дня!\n\n🎮 Сегодня отличный день для SO‘ZDON! Вперёд! 🚀"
    },
    "en": {
        "welcome": "🎉 Welcome to SO‘ZDON!\n\nFun word games are waiting for you. You won't get bored! 😍❄️",
        "join": "📢 Join our channel to start playing!",
        "check": "Check subscription",
        "not_joined": "❌ You haven't joined the channel yet.",
        "ready": "✅ Subscription confirmed! You can play now.",
        "play": "🎮 Play game",
        "daily": "☀️ Hello, {name}! Have a wonderful day!\n\n🎮 Today is another great day to play SO‘ZDON! Let's go! 🚀"
    }
}

def load_users():
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def language_buttons():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="lang_uz"),
            InlineKeyboardButton("🇹🇯 Тоҷикӣ", callback_data="lang_tj")
        ],
        [
            InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")
        ]
    ])

def channel_buttons(lang):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Kanalga qo‘shilish", url="https://t.me/matrang_n_011")],
        [InlineKeyboardButton(TEXT[lang]["check"], callback_data="check")]
    ])

def game_button(lang):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(
            TEXT[lang]["play"],
            web_app=WebAppInfo(url=GAME_URL)
        )
    ]])

async def daily_message(context: ContextTypes.DEFAULT_TYPE):
    user_id = str(context.job.data)
    users = load_users()
    user = users.get(user_id)

    if not user:
        return

    lang = user.get("lang", "uz")
    name = user.get("name", "Do‘stim")

    try:
        await context.bot.send_message(
            chat_id=int(user_id),
            text=TEXT[lang]["daily"].format(name=name)
        )
    except Exception as e:
        logging.warning("Daily message failed: %s", e)

def schedule_daily(app, user_id):
    app.job_queue.run_daily(
        daily_message,
        time=datetime.time(9, 0, tzinfo=TZ),
        data=int(user_id),
        name=f"daily_{user_id}",
        job_kwargs={"misfire_grace_time": 3600}
    )

async def post_init(app):
    users = load_users()
    for user_id in users:
        schedule_daily(app, user_id)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌐 Tilni tanlang / Забони худро интихоб кунед / Choose your language:",
        reply_markup=language_buttons()
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    users = load_users()
    user_id = str(query.from_user.id)

    if query.data.startswith("lang_"):
        lang = query.data.replace("lang_", "")
        users[user_id] = {
            "lang": lang,
            "name": query.from_user.first_name or "Do‘stim"
        }
        save_users(users)
        schedule_daily(context.application, user_id)

        if STICKER_ID:
            try:
                await query.message.reply_sticker(STICKER_ID)
            except Exception:
                pass

        await query.message.reply_text(TEXT[lang]["welcome"])
        await query.message.reply_text(
            TEXT[lang]["join"],
            reply_markup=channel_buttons(lang)
        )
        return

    user = users.get(user_id)

    if not user:
        await query.message.reply_text(
            "Avval tilni tanlang:",
            reply_markup=language_buttons()
        )
        return

    lang = user["lang"]

    if query.data == "check":
        try:
            member = await context.bot.get_chat_member(
                CHANNEL, query.from_user.id
            )
            if member.status in ["member", "administrator", "creator"]:
                await query.message.reply_text(
                    TEXT[lang]["ready"],
                    reply_markup=game_button(lang)
                )
            else:
                await query.answer(
                    TEXT[lang]["not_joined"],
                    show_alert=True
                )
        except Exception:
            await query.answer(
                "Kanal a'zoligini tekshirib bo‘lmadi.",
                show_alert=True
            )

async def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN sozlanmagan!")

    app = (
        Application.builder()
        .token(TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))

    print("SO‘ZDON bot ishga tushdi!")
    await app.initialize()
    await app.start()
    await app.updater.start_polling()

    import asyncio
    await asyncio.Event().wait()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
