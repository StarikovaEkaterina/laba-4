import json
import logging
import requests
import asyncio
from bs4 import BeautifulSoup

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.filters import Command


BOT_TOKEN = "8519709183:AAH5mEQy72ql4lFcrR85-qg9bUYt5g6_Jjs"
USERS_FILE = "users.json"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def load_users():
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

users = load_users()

def get_user(user_id: int):
    user_id = str(user_id)
    if user_id not in users:
        users[user_id] = {
            "language": "en"
        }
        save_users(users)
    return users[user_id]


def get_random_fact(language="en"):
    try:
        if language == "ru":
            url = "https://randstuff.ru/fact/"
            response = requests.get(url, timeout=5)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            fact_div = soup.find("table")

            if not fact_div:
                return "❌ Не удалось получить факт."

            fact = fact_div.get_text(strip=True)

        else:
            url = "https://uselessfacts.jsph.pl/random.json?language=en"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            fact = response.json()["text"]

        return fact[:4000]

    except Exception:
        return "❌ Ошибка при получении факта."


def language_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🇬🇧 English")],
            [KeyboardButton(text="🇷🇺 Русский")]
        ],
        resize_keyboard=True
    )


@dp.message(Command("start"))
async def start_cmd(message: Message):
    get_user(message.from_user.id)
    await message.answer(
        "👋 Привет!\n\n"
        "Я Telegram-бот с интересными фактами 🤓\n\n"
        "📌 Команды:\n"
        "/fact — случайный факт\n"
        "/settings — настройки\n"
        "/help — помощь"
    )

@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "📖 Справка:\n\n"
        "/fact — получить интересный факт\n"
        "/settings — изменить язык фактов\n\n"
        "Факты берутся из открытого API 🌐"
    )

@dp.message(Command("fact"))
async def fact_cmd(message: Message):
    user = get_user(message.from_user.id)
    fact = get_random_fact(user["language"])
    await message.answer(f"📌 Интересный факт:\n\n{fact}")


@dp.message(Command("settings"))
async def settings_cmd(message: Message):
    await message.answer(
        "⚙️ Выберите язык фактов:",
        reply_markup=language_keyboard()
    )

@dp.message(F.text == "🇬🇧 English")
async def set_english(message: Message):
    user = get_user(message.from_user.id)
    user["language"] = "en"
    save_users(users)

    await message.answer(
        "✅ Язык установлен: English",
        reply_markup=ReplyKeyboardRemove()
    )

@dp.message(F.text == "🇷🇺 Русский")
async def set_russian(message: Message):
    user = get_user(message.from_user.id)
    user["language"] = "ru"
    save_users(users)

    await message.answer(
        "✅ Язык установлен: Русский",
        reply_markup=ReplyKeyboardRemove()
    )


@dp.message()
async def unknown_message(message: Message):
    await message.answer(
        "❓ Я не понимаю это сообщение.\n"
        "Напишите /help для списка команд."
    )


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
