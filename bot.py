import asyncio
import os
import sqlite3
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile
from PIL import Image
import subprocess

# === Настройки логирования ===
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# === Настройки ===
API_TOKEN = "7668076801:AAFgm3gz_jJIlz4Ji341SxKOeOxv-H5roco"
PHOTO_DIR = "photos"
DB_FILE = "database_chat.db"
GENERATE_SCRIPT = "gen_dgen.py"
GENERATE_CIRK = "cirk_make.py"

# === Создаем директорию для фото если нет ===
os.makedirs(PHOTO_DIR, exist_ok=True)

# === Инициализация бота ===
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# === Инициализация базы данных ===
def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS photos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                path TEXT
            )
        ''')
        conn.commit()

# === Сохраняем сообщение в БД ===
def save_message(text):
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute('INSERT INTO messages (text) VALUES (?)', (text,))
        conn.commit()

# === Сохраняем фото в директорию и БД ===
async def save_photo(photo: types.PhotoSize):
    try:
        file = await bot.get_file(photo.file_id)
        temp_path = f"{PHOTO_DIR}/temp_{photo.file_unique_id}.jpg"
        final_path = f"{PHOTO_DIR}/{photo.file_unique_id}.jpg"

        # Скачиваем фото
        await bot.download_file(file.file_path, temp_path)

        # Проверяем, существует ли файл
        if not os.path.exists(temp_path):
            logging.error(f"Файл {temp_path} не был скачан")
            return

        # Сжимаем фото
        img = Image.open(temp_path)
        img.save(final_path, optimize=True, quality=80)
        os.remove(temp_path)

        # Сохраняем путь в БД
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute('INSERT INTO photos (path) VALUES (?)', (final_path,))
            conn.commit()
    except Exception as e:
        logging.error(f"Ошибка при обработке фото: {e}")
        raise

# === Хэндлер на команду /lkdgen ===
@dp.message(Command("lkdgen"))
async def handle_generate(message: Message):
    logging.info(f"Получена команда /lkdgen от {message.from_user.id}")
    try:
        # Указываем рабочую директорию для скрипта
        script_dir = os.path.dirname(os.path.abspath(__file__))
        logging.info(f"Запускаем {GENERATE_SCRIPT} в директории {script_dir}")
        result = subprocess.run(["python", GENERATE_SCRIPT], cwd=script_dir, check=True, capture_output=True, text=True)
        logging.info(f"Скрипт выполнен: {result.stdout}")
        
        output_file = os.path.join(script_dir, "output.jpg")
        logging.info(f"Проверяем наличие файла {output_file}")
        if os.path.exists(output_file):
            logging.info(f"Файл {output_file} найден, отправляем")
            # Используем FSInputFile для отправки файла
            photo = FSInputFile(path=output_file)
            await message.answer_photo(photo)
        else:
            logging.error(f"Файл {output_file} не найден")
            await message.answer("❌ Генерация завершилась, но файл не найден.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Ошибка при выполнении скрипта: {e.stderr}")
        await message.answer(f"❌ Ошибка при генерации изображения: {e.stderr}")
    except Exception as e:
        logging.error(f"Неожиданная ошибка: {e}")
        await message.answer(f"❌ Неожиданная ошибка: {e}")

# === Хэндлер на команду /lkdvid с видео ===
@dp.message(Command("lkdvid"))
async def handle_video_circle(message: Message):
    logging.info(f"Получена команда /lkdvid от {message.from_user.id}")
    if not message.video:
        await message.answer("без видоса команда /lkdvid не работает:с.)")
        return

    try:
        # Скачиваем видео во временный файл
        file = await bot.get_file(message.video.file_id)
            #temp_path = f"{PHOTO_DIR}/temp_{message.video.file_unique_id}.mp4"
        temp_path = f"input.mp4"
        final_path = f"output.mp4"
        await bot.download_file(file.file_path, temp_path)

        # скрипт для ужимки видео
        script_dir = os.path.dirname(os.path.abspath(__file__))
        logging.info(f"Запускаем {GENERATE_CIRK} в директории {script_dir}")
        result = subprocess.run(["python", GENERATE_CIRK], cwd=script_dir, check=True, capture_output=True, text=True)
        logging.info(f"Скрипт выполнен: {result.stdout}")

        # Отправляем кружок
        video_note = FSInputFile(final_path)
        await bot.send_video_note(chat_id=message.chat.id, video_note=video_note)

    except Exception as e:
        logging.error(f"Ошибка при обработке видео: {e}")
        await message.answer(f"❌ Ошибка при создании кружка: {e}")








# === Хэндлер на новые фотографии ===
@dp.message(F.content_type == "photo")
async def handle_photo(message: Message):
    try:
        largest_photo = message.photo[-1]
        await save_photo(largest_photo)
        if message.caption:
            save_message(message.caption)
        #await message.answer("Фото сохранено!")
    except Exception as e:
        logging.error(f"Ошибка при сохранении фото: {e}")
        #await message.answer(f"❌ Ошибка при сохранении фото: {e}")

# === Хэндлер на новые текстовые сообщения (последний по приоритету) ===
@dp.message(F.content_type == "text")
async def handle_text(message: Message):
    try:
        logging.info(f"Получено текстовое сообщение: {message.text}")
        save_message(message.text)
        #await message.answer("Сообщение сохранено!")
    except Exception as e:
        logging.error(f"Ошибка при сохранении сообщения: {e}")
        #await message.answer(f"❌ Ошибка при сохранении сообщения: {e}")

# === Запуск бота ===
async def main():
    init_db()
    logging.info("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
