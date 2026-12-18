import os
import sqlite3
import requests
from flask import Flask, request

app = Flask(__name__)

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}"
CHANNEL = "@matrang_n_011"
GAME_URL = "https://sozdon-game.onrender.com"

LANGUAGES = {
    "uz": {
        "welcome": "🎉 SO‘ZDON botimizga xush kelibsiz! Bu yerda sizni qiziqarli so‘z o‘yinlari kutmoqda. Zerikmaysiz! 😍❄️",
        "join": "📢 O‘yinni boshlash uchun kanalimizga a’zo bo‘ling.",
        "check": "✅ A’zolikni tekshirish",
        "play": "🎮 O‘yin o‘ynash",
        "not_joined": "❌ Avval kanalga a’zo bo‘ling!",
        "daily": "☀️ Salom, {name}! Xayrli kun! 🎮 Bugun ham SO‘ZDON o‘ynaydigan kun! Olg‘a! 🚀",
        "profile": "👤 Profil",
        "results": "🏆 Natijalar"
    },
    "tj": {
        "welcome": "🎉 Ба SO‘ZDON хуш омадед! Дар ин ҷо шуморо бозиҳои ҷолиби калима интизоранд! ❄️",
        "join": "📢 Барои оғоз ба канал ҳамроҳ шавед.",
        "check": "✅ Санҷидани обуна",
        "play": "🎮 Бозӣ кардан",
        "not_joined": "❌ Аввал ба канал ҳамроҳ шавед!",
        "daily": "☀️ Салом, {name}! Рӯзи хуш! 🎮 Имрӯз ҳам рӯзи бозии SO‘ZDON аст! 🚀",
        "profile": "👤 Профил",
        "results": "🏆 Натиҷаҳо"
    },
    "ru": {
        "welcome": "🎉 Добро пожаловать в SO‘ZDON! Вас ждут интересные словесные игры! ❄️",
        "join": "📢 Подпишитесь на канал, чтобы начать игру.",
        "check": "✅ Проверить подписку",
        "play": "🎮 Играть",
        "not_joined": "❌ Сначала подпишитесь на канал!",
        "daily": "☀️ Привет, {name}! Хорошего дня! 🎮 Пора играть в SO‘ZDON! 🚀",
        "profile": "👤 Профиль",
        "results": "🏆 Результаты"
    },
    "en": {
        "welcome": "🎉 Welcome to SO‘ZDON! Interesting word games are waiting for you! ❄️",
        "join": "📢 Join our channel to start playing.",
        "check": "✅ Check subscription",
        "play": "🎮 Play",
        "not_joined": "❌ Please join the channel first!",
        "daily": "☀️ Hello, {name}! Have a great day! 🎮 Time to play SO‘ZDON! 🚀",
        "profile": "👤 Profile",
        "results": "🏆 Results"
    }
}

def db():
    con = sqlite3.connect("sozdon.db")
    con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            lang TEXT,
            points INTEGER DEFAULT 0
        )
    """)
    return con

def send(chat_id, text, keyboard=None):
    data = {"chat_id": chat_id, "text": text}
    if keyboard:
        data["reply_markup"] = keyboard
    requests.post(API + "/sendMessage", json=data, timeout=20)

def language_keyboard():
    return {
        "inline_keyboard": [
            [{"text": "🇺🇿 O‘zbekcha", "callback_data": "lang_uz"}],
            [{"text": "🇹🇯 Тоҷикӣ", "callback_data": "lang_tj"}],
            [{"text": "🇷🇺 Русский", "callback_data": "lang_ru"}],
            [{"text": "🇬🇧 English", "callback_data": "lang_en"}]
        ]
    }

def is_member(user_id):
    try:
        r = requests.get(
            API + "/getChatMember",
            params={"chat_id": CHANNEL, "user_id": user_id},
            timeout=15
        ).json()

        if not r.get("ok"):
            return False

        status = r["result"]["status"]
        return status in ["member", "administrator", "creator"]
    except:
        return False

def show_join(chat_id, lang):
    t = LANGUAGES[lang]
    keyboard = {
        "inline_keyboard": [
            [{"text": "📢 Kanalga kirish", "url": "https://t.me/matrang_n_011"}],
            [{"text": t["check"], "callback_data": "check"}]
        ]
    }
    send(chat_id, t["join"], keyboard)

def main_menu(chat_id, lang):
    t = LANGUAGES[lang]
    keyboard = {
        "inline_keyboard": [
            [{"text": t["play"], "web_app": {"url": GAME_URL}}],
            [
                {"text": t["profile"], "callback_data": "profile"},
                {"text": t["results"], "callback_data": "results"}
            ],
            [{"text": "🌐 Tilni o‘zgartirish", "callback_data": "change_lang"}]
        ]
    }
    send(chat_id, t["welcome"], keyboard)

@app.route("/", methods=["GET"])
def home():
    return "SOZDON BOT IS WORKING!"

@app.route("/webhook", methods=["POST"])
def webhook():
    update = request.json or {}

    if "message" in update:
        msg = update["message"]
        chat_id = msg["chat"]["id"]
        user_id = msg["from"]["id"]
        name = msg["from"].get("first_name", "Do‘st")
        text = msg.get("text", "")

        if text == "/start":
            send(chat_id, "🌍 Tilni tanlang / Выберите язык:", language_keyboard())

    if "callback_query" in update:
        q = update["callback_query"]
        data = q["data"]
        chat_id = q["message"]["chat"]["id"]
        user = q["from"]
        user_id = user["id"]
        name = user.get("first_name", "Do‘st")

        requests.post(API + "/answerCallbackQuery",
                      json={"callback_query_id": q["id"]},
                      timeout=10)

        if data.startswith("lang_"):
            lang = data.split("_")[1]
            con = db()
            con.execute(
                "INSERT OR REPLACE INTO users (user_id,name,lang,points) VALUES (?, ?, ?, COALESCE((SELECT points FROM users WHERE user_id=?),0))",
                (user_id, name, lang, user_id)
            )
            con.commit()
            con.close()
            show_join(chat_id, lang)

        elif data == "change_lang":
            send(chat_id, "🌍 Tilni tanlang:", language_keyboard())

        elif data == "check":
            con = db()
            row = con.execute(
                "SELECT lang FROM users WHERE user_id=?", (user_id,)
            ).fetchone()
            con.close()

            if not row:
                send(chat_id, "Avval /start bosing.")
                return "OK"

            lang = row[0]
            if is_member(user_id):
                main_menu(chat_id, lang)
            else:
                send(chat_id, LANGUAGES[lang]["not_joined"])
                show_join(chat_id, lang)

        elif data in ["profile", "results"]:
            con = db()
            row = con.execute(
                "SELECT name,lang,points FROM users WHERE user_id=?",
                (user_id,)
            ).fetchone()
            con.close()

            if row:
                lang = row[1]
                if not is_member(user_id):
                    show_join(chat_id, lang)
                    return "OK"

                if data == "profile":
                    send(chat_id, f"👤 {row[0]}\n🌍 {lang.upper()}\n🏆 {row[2]} ball")
                else:
                    send(chat_id, f"🏆 Jami to‘plangan ball: {row[2]}")

    return "OK"

@app.route("/daily", methods=["GET"])
def daily():
    secret = os.environ.get("CRON_SECRET", "")
    if not secret or request.args.get("key") != secret:
        return "Forbidden", 403

    con = db()
    users = con.execute(
        "SELECT user_id,name,lang FROM users"
    ).fetchall()
    con.close()

    for user_id, name, lang in users:
        if lang in LANGUAGES:
            send(user_id, LANGUAGES[lang]["daily"].format(name=name))

    return "Daily messages sent!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
