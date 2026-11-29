import asyncio
import logging
import os

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- Вопросы: текст + варианты + индекс правильного ---
QUESTIONS = [
    {"q": "Сколько будет 2 + 2?", "options": ["3", "4", "5"], "correct": 1},
    {"q": "Что больше любишь?", "options": ["киндер буэно", "пиво", "я"], "correct": 2},
    {"q": "Сколько мы сделали настоек?", "options": ["2", "3", "настойки?"], "correct": 1},
    {"q": "С какими вкусами?", "options": ["лимон-мандарин-ягодки", "лимон-лайм-клок волос", "гранат-коровка-мята"], "correct": 0},
]

# Состояние игроков: user_id -> {"step": int, "score": int}
games: dict[int, dict] = {}
# Рекорды: user_id -> {"name": str, "best": int}
records: dict[int, dict] = {}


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
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        "Я бот-викторина. Команды:\n"
        "/quiz — начать викторину\n"
        "/top — таблица лидеров\n"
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
    if not records:
        await message.answer("Пока никто не играл. Будь первым — /quiz!")
        return
    top = sorted(records.items(), key=lambda x: x[1]["best"], reverse=True)[:10]
    lines = ["🏆 Таблица лидеров:\n"]
    for i, (uid, data) in enumerate(top, 1):
        lines.append(f"{i}. {data['name']} — {data['best']}")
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
        # Викторина окончена
        score = game["score"]
        name = callback.from_user.first_name
        prev = records.get(uid, {}).get("best", 0)
        if score > prev:
            records[uid] = {"name": name, "best": score}
        del games[uid]
        await callback.message.edit_text(
            f"{feedback}\n\n🏁 Викторина окончена!\n"
            f"Твой результат: {score} из {len(QUESTIONS)}\n"
            f"Лучший результат: {records[uid]['best']}\n\n"
            f"Ещё раз — /quiz, лидеры — /top"
        )
    else:
        text, keyboard = build_question(uid)
        await callback.message.edit_text(
            f"{feedback}\n\n{text}", reply_markup=keyboard
        )

    await callback.answer()


async def main():
    print("Бот запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())