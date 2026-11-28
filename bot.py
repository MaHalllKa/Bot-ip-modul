import asyncio
import logging
from pathlib import Path
from datetime import datetime

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

BOT_TOKEN = "8951849770:AAHiRrnLURX5u8J1FzZK86a7YuWqIF9kiTg"
MANAGER_CHAT_ID = 1793704120          # <-- chat_id менеджера (число)
PDF_PATH = Path("catalog.pdf")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# Чтобы не спамить менеджера при повторных /start — запоминаем, кто уже активировал.
# (в памяти; при перезапуске сбрасывается — для продакшена лучше SQLite)
activated_users: set[int] = set()


def user_info(message: Message) -> str:
    u = message.from_user
    username = f"@{u.username}" if u.username else "—"
    return (
        f"👤 <b>{u.full_name}</b>\n"
        f"🆔 ID: <code>{u.id}</code>\n"
        f"🔗 Username: {username}\n"
        f"🌐 Язык: {u.language_code or '—'}"
    )


@dp.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user

    # 1) Отправляем приветствие и файл пользователю
    await message.answer(
        f"Привет, {user.first_name}!\n\n"
        "На связи команда Ip-modul"
        "Держи каталог домов в PDF 👇"
    )

    if not PDF_PATH.exists():
        await message.answer("⚠️ Файл каталога временно недоступен.")
        await bot.send_message(
            MANAGER_CHAT_ID,
            f"⚠️ Пользователь нажал /start, но PDF-файл отсутствует на сервере.\n\n"
            f"{user_info(message)}"
        )
        return

    document = FSInputFile(PDF_PATH, filename="Каталог.pdf")
    await message.answer_document(
        document=document,
        caption="📘 Ваш каталог товаров. Приятного просмотра!"
    )

    # 2) Уведомляем менеджера (только при первой активации)
    if user.id not in activated_users:
        activated_users.add(user.id)

        now = datetime.now().strftime("%d.%m.%Y %H:%M")
        text = (
            "🔔 <b>Новая активация бота</b>\n\n"
            f"{user_info(message)}\n\n"
            f"📥 Скачал каталог\n"
            f"🕒 {now}"
        )

        try:
            await bot.send_message(MANAGER_CHAT_ID, text)
        except Exception as e:
            logging.exception("Не удалось отправить уведомление менеджеру: %s", e)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
