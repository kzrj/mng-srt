import asyncio
import io
import logging
import os

import httpx
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
BACKEND_URL = os.environ.get("BACKEND_URL", "http://backend:8000")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я принимаю фото полок магазина.\n"
        "Отправь фото — я распознаю товары и сохраню результат."
    )


@dp.message(F.photo)
async def handle_photo(message: Message):
    await message.answer("Получил фото, обрабатываю...")

    user = message.from_user
    photo = message.photo[-1]  # largest size

    # download photo bytes
    file = await bot.get_file(photo.file_id)
    buf = io.BytesIO()
    await bot.download_file(file.file_path, buf)
    buf.seek(0)

    # send to backend
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            resp = await client.post(
                f"{BACKEND_URL}/api/checks/upload",
                files={"photo": ("photo.jpg", buf, "image/jpeg")},
                data={
                    "telegram_id": str(user.id),
                    "username": user.username or "",
                    "full_name": user.full_name or "",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            check_id = data["check_id"]
            await message.answer(
                f"Фото принято! ID проверки: {check_id}\n"
                "Результат будет готов через несколько секунд — смотри в дашборде."
            )
        except Exception as e:
            logger.exception("Failed to upload photo")
            await message.answer(f"Ошибка при загрузке фото: {e}")


@dp.message(F.document)
async def handle_document(message: Message):
    doc = message.document
    if not doc.mime_type or not doc.mime_type.startswith("image/"):
        await message.answer("Пожалуйста, отправь фото, а не документ без изображения.")
        return

    await message.answer("Получил фото как документ, обрабатываю...")

    user = message.from_user
    file = await bot.get_file(doc.file_id)
    buf = io.BytesIO()
    await bot.download_file(file.file_path, buf)
    buf.seek(0)

    ext = (doc.file_name or "photo.jpg").rsplit(".", 1)[-1].lower()

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            resp = await client.post(
                f"{BACKEND_URL}/api/checks/upload",
                files={"photo": (f"photo.{ext}", buf, doc.mime_type)},
                data={
                    "telegram_id": str(user.id),
                    "username": user.username or "",
                    "full_name": user.full_name or "",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            await message.answer(f"Принято! ID проверки: {data['check_id']}")
        except Exception as e:
            logger.exception("Failed to upload document-photo")
            await message.answer(f"Ошибка: {e}")


async def main():
    logger.info("Starting bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
