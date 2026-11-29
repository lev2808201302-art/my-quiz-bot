import os
import aiosqlite

# Если мы на Railway (там есть переменная RAILWAY_ENVIRONMENT), 
# используем постоянный диск. Иначе — создаем файл рядом с кодом.
if os.getenv("RAILWAY_ENVIRONMENT"):
    DB_NAME = "/app/data/quiz.db"
else:
    DB_NAME = "quiz.db"

async def init_db():
    """Создает таблицу, если её нет"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                name TEXT,
                best_score INTEGER DEFAULT 0
            )
        """)
        await db.commit()

async def update_score(user_id: int, name: str, score: int):
    """Обновляет рекорд, если новый больше старого"""
    async with aiosqlite.connect(DB_NAME) as db:
        # Проверяем, есть ли пользователь
        async with db.execute("SELECT best_score FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
        
        if row is None:
            # Новый пользователь
            await db.execute("INSERT INTO users (user_id, name, best_score) VALUES (?, ?, ?)", (user_id, name, score))
        elif score > row[0]:
            # Обновляем рекорд и имя (вдруг поменял)
            await db.execute("UPDATE users SET best_score = ?, name = ? WHERE user_id = ?", (score, name, user_id))
        
        await db.commit()

async def get_top(limit: int = 10):
    """Возвращает список топ-игроков"""
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT name, best_score FROM users ORDER BY best_score DESC LIMIT ?", (limit,)) as cursor:
            return await cursor.fetchall()