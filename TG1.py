import asyncio
import logging
import os
import db
import random

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=TOKEN)
dp = Dispatcher()
import aiohttp
from datetime import datetime
import asyncio

# --- НАСТРОЙКИ ---
# Словарь городов: (Широта, Долгота)
CITIES = {
    "spb": {"name": "Санкт-Петербург", "lat": 59.9343, "lon": 30.3351},
    "mtsensk": {"name": "Мценск", "lat": 53.2784, "lon": 36.5750},
    "ufa": {"name": "Уфа", "lat": 54.7388, "lon": 55.9721},
}

# Твой ID (только погода)
MY_ID = 918344088 

# ID девушки (погода + таблетки)
GF_ID = 735456079  # <-- Замени на её настоящий ID

# Список напоминаний: (время по UTC, текст)
REMINDERS = [
    # Утро
    ("06:00", "☀️ Доброе утро! Вот погода на сегодня:", "all"),       # Погода для обоих
    ("06:01", "💊 Не забудь выпить утренние таблетки после завтрака!", "gf"),  # Таблетки только ей
    
    # Вечер
    ("20:00", "🌙 Уже 23:00. Пора отдыхать!", "all"),                 # Вечернее для обоих
    ("20:01", "💊 Не забудь выпить вечерние таблетки после ужина!", "gf"),    # Таблетки только ей
]
# Комплименты для девушки (выбираются случайно)
COMPLIMENTS = [
    "Ты самая красивая на свете! ✨",
    "Твоя улыбка делает этот мир лучше. 😊",
    "Ты умница и у тебя всё получится! 💪",
    "С тобой каждый день как праздник. 🎉",
    "Ты — мое самое любимое чудо. ❤️",
]

# Забавные факты (выбираются случайно)
FACTS = [
    "🐙 У осьминога три сердца. Представь, как ему тяжело!",
    "🍯 Мёд никогда не портится. Археологи находили съедобный мёд в гробницах фараонов.",
    "🌍 Земля — единственная планета в Солнечной системе, названная не в честь бога.",
    "🍌 Бананы — это ягоды, а малина — нет. Ботаника полна сюрпризов!",
    "🦩 Розовый цвет фламинго зависит от того, сколько креветок они съели.",
]

sent_today = set()

# --- ФУНКЦИЯ ПОГОДЫ ---
async def get_weather_text(lat, lon, city_name):
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&"
        f"current=temperature_2m,weather_code,wind_speed_10m&timezone=auto"
    )
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as resp:
                data = await resp.json()
                temp = data['current']['temperature_2m']
                wind = data['current']['wind_speed_10m']
                code = data['current']['weather_code']
                
                weather_desc = "Ясно"
                if code in [1, 2, 3]: weather_desc = "Облачно"
                elif code in [45, 48]: weather_desc = "Туман"
                elif code in [51, 53, 55, 61, 63, 65, 80, 81, 82]: weather_desc = "Дождь"
                elif code in [71, 73, 75, 77, 85, 86]: weather_desc = "Снег"
                elif code in [95, 96, 99]: weather_desc = "Гроза"
                
                return (
                    f"📍 {city_name}\n"
                    f"🌡️ Температура: {temp}°C\n"
                    f"☁️ {weather_desc}\n"
                    f"💨 Ветер: {wind} км/ч"
                )
    except Exception as e:
        return f"Не удалось получить погоду 😔\nОшибка: {e}"

# --- КОМАНДА /weather ---
@dp.message(Command("weather"))
async def cmd_weather(message: Message):
    # Создаем кнопки для каждого города
    buttons = [
        [InlineKeyboardButton(text=data["name"], callback_data=f"w:{key}")]
        for key, data in CITIES.items()
    ]
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("Выбери город для прогноза:", reply_markup=keyboard)

# Обработчик нажатий на кнопки погоды
@dp.callback_query(F.data.startswith("w:"))
async def handle_weather_city(callback: CallbackQuery):
    city_key = callback.data.split(":")[1]
    city = CITIES[city_key]
    
    await callback.answer("Загружаю погоду...")
    
    text = await get_weather_text(city["lat"], city["lon"], city["name"])
    await callback.message.edit_text(text)

async def get_hug_gif():
    # Прямые ссылки на красивые гифки с объятиями
    gifs = [
        "https://media.giphy.com/media/3o7TKoWXv3I8XK0q7C/giphy.gif",
        "https://media.giphy.com/media/l2QDM9Jnim1YVILXa/giphy.gif",
        "https://media.giphy.com/media/od5H3PmEG5EVq/giphy.gif",
        "https://media.giphy.com/media/3o6Zt6MHLcO7h4sA2k/giphy.gif",
        "https://media.giphy.com/media/26BRv0ThflsHCqDrG/giphy.gif"
    ]
    return random.choice(gifs)

@dp.message(Command("hug"))
async def cmd_hug(message: Message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    # 1. Отправляем сообщение о начале поиска тому, кто нажал
    await message.answer("Ищу самые крепкие объятия... 🫂")
    
    gif_url = await get_hug_gif()
    
    # 2. Отправляем гифку тому, кто нажал
    if gif_url:
        await message.answer_animation(
            animation=gif_url, 
            caption=f"Крепко обнимаю тебя, {user_name}! ❤️"
        )
    else:
        await message.answer(f"Обнимаю тебя крепко-крепко, {user_name}! ❤️")
        
    # 3. Отправляем уведомление второму человеку
    # Если написал ты (MY_ID), уведомляем её (GF_ID). И наоборот.
    target_id = None
    if user_id == MY_ID:
        target_id = GF_ID
    elif user_id == GF_ID:
        target_id = MY_ID
        
    if target_id:
        try:
            await bot.send_message(
                chat_id=target_id, 
                text=f"🔔 {user_name} соскучился(ась) и отправил(а) тебе объятия! Ответь командой /hug 🫂"
            )
        except Exception as e:
            print(f"Не удалось отправить уведомление: {e}")

# --- ФОНОВАЯ ЗАДАЧА ДЛЯ НАПОМИНАНИЙ ---
async def reminder_loop():
    # ...

# --- ФОНОВАЯ ЗАДАЧА ДЛЯ НАПОМИНАНИЙ ---
 async def reminder_loop():
    global sent_today
    while True:
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        
        if current_time == "00:00":
            sent_today.clear()
            
        for time_str, text, target in REMINDERS:
            if current_time == time_str and time_str not in sent_today:
                # Формируем список тех, кому нужно отправить
                recipients = []
                if target in ("all", "me"):
                    recipients.append(MY_ID)
                if target in ("all", "gf"):
                    recipients.append(GF_ID)
                
                for chat_id in recipients:
                    try:
                        # Отправляем основное сообщение
                        await bot.send_message(chat_id=chat_id, text=text)
                        
                        # Утреннее сообщение (06:00): погода + факт (только для девушки)
                        if time_str == "06:00":
                            weather = await get_weather_text(CITIES["spb"]["lat"], CITIES["spb"]["lon"], CITIES["spb"]["name"])
                            await bot.send_message(chat_id=chat_id, text=weather)
                            
                            if chat_id == GF_ID:
                                fact = random.choice(FACTS)
                                await bot.send_message(chat_id=chat_id, text=f"🎲 А знаешь ли ты?\n\n{fact}")
                                
                        # Вечернее сообщение (20:00): комплимент (только для девушки)
                        if time_str == "20:00" and chat_id == GF_ID:
                            compliment = random.choice(COMPLIMENTS)
                            await bot.send_message(chat_id=chat_id, text=f"💌 {compliment}")
                            
                    except Exception as e:
                        print(f"Ошибка отправки для {chat_id}: {e}")
                
                sent_today.add(time_str)
                
        await asyncio.sleep(30)

# --- Вопросы: текст + варианты + индекс правильного ---
QUESTIONS = [
    {"q": "Сколько будет 2 + 2?", "options": ["3", "4", "5"], "correct": 1},
    {"q": "Что больше любишь?", "options": ["киндер буэно", "пиво", "я"], "correct": 2},
    {"q": "Сколько мы сделали настоек?", "options": ["2", "3", "настойки?"], "correct": 1},
    {"q": "С какими вкусами?", "options": ["лимон-мандарин-ягодки", "лимон-лайм-клок волос", "гранат-коровка-мята"], "correct": 0},
]

# Состояние игроков: user_id -> {"step": int, "score": int}
games: dict[int, dict] = {}


def build_question(user_id: int) -> tuple[str, InlineKeyboardMarkup]:
    game = games[user_id]
    q = QUESTIONS[game["step"]]
    buttons = [
        [InlineKeyboardButton(text=opt, callback_data=f"ans:{i}")]
        for i, opt in enumerate(q["options"])
    ]
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    text = f"Вопрос {game['step'] + 1}/{len(QUESTIONS)}\n\n{q['q']}"
    return text, keyboard


@dp.message(Command("start"))
async def cmd_start(message: Message):
    print(f"DEBUG: Пришел новый пользователь! ID = {message.from_user.id}, Имя = {message.from_user.first_name}") # <-- Добавь это
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        f"Твой ID для напоминаний: {message.from_user.id}\n\n"  # <-- Вот он!
        "Я бот-викторина. Команды:\n"
        "/quiz — начать викторину\n"
        "/top — таблица лидеров\n"
        "/weather — погода\n"
        "/hug — получить виртуальные объятия 🫂\n"
        "/stop — остановить"
    )


@dp.message(Command("quiz"))
async def cmd_quiz(message: Message):
    uid = message.from_user.id
    games[uid] = {"step": 0, "score": 0}
    text, keyboard = build_question(uid)
    await message.answer(text, reply_markup=keyboard)


@dp.message(Command("stop"))
async def cmd_stop(message: Message):
    uid = message.from_user.id
    if uid in games:
        del games[uid]
    await message.answer("Викторина остановлена. Напиши /quiz чтобы начать заново.")


@dp.message(Command("top"))
async def cmd_top(message: Message):
    top = await db.get_top()
    if not top:
        await message.answer("Пока никто не играл. Будь первым — /quiz!")
        return
    
    lines = ["🏆 Таблица лидеров:\n"]
    for i, (name, score) in enumerate(top, 1):
        lines.append(f"{i}. {name} — {score}")
    await message.answer("\n".join(lines))


@dp.callback_query(F.data.startswith("ans:"))
async def handle_answer(callback: CallbackQuery):
    uid = callback.from_user.id
    if uid not in games:
        await callback.answer("Сначала напиши /quiz", show_alert=True)
        return

    chosen = int(callback.data.split(":")[1])
    game = games[uid]
    q = QUESTIONS[game["step"]]

    if chosen == q["correct"]:
        game["score"] += 1
        feedback = "✅ Верно!"
    else:
        correct_text = q["options"][q["correct"]]
        feedback = f"❌ Неверно. Правильный ответ: {correct_text}"

    game["step"] += 1

    if game["step"] >= len(QUESTIONS):
        score = game["score"]
        name = callback.from_user.first_name
        
        # Сохраняем в базу данных
        await db.update_score(uid, name, score)
        
        del games[uid]
        await callback.message.edit_text(
            f"{feedback}\n\n🏁 Викторина окончена!\n"
            f"Твой результат: {score} из {len(QUESTIONS)}\n\n"
            f"Ещё раз — /quiz, лидеры — /top"
        )
    else:
        text, keyboard = build_question(uid)
        await callback.message.edit_text(
            f"{feedback}\n\n{text}", reply_markup=keyboard
        )

    await callback.answer()


async def main():
    await db.init_db()  # Инициализируем базу при старте
    print("Бот запущен!")
    
    # Запускаем фоновую задачу для напоминаний
    asyncio.create_task(reminder_loop())
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())