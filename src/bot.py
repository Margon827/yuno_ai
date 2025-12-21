import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
import src.config as config
from src.consciousness import Consciousness
from src.database import YunoDatabase

# Настройка логирования
logging.basicConfig(level=logging.INFO)

class YunoBot:
    def __init__(self, db: YunoDatabase):
        self.db = db
        self.consciousness = Consciousness(db)
        self.bot = Bot(token=config.TELEGRAM_TOKEN)
        self.dp = Dispatcher()
        
        # Регистрация хендлеров
        self.dp.message.register(self.start_handler, CommandStart())
        self.dp.message.register(self.message_handler)

    async def start_handler(self, message: Message):
        """Реакция на /start только для владельца"""
        if message.from_user.id != config.ALLOWED_USER_ID:
            return
        await message.answer("... (Юно моргает, глядя на экран) Ты здесь. Я чувствую тебя.")

    async def message_handler(self, message: Message):
        """Обработка сообщений с защитой по ID"""
        # Проверка: если пишет не хозяин — игнорируем
        if message.from_user.id != config.ALLOWED_USER_ID:
            return

        if not message.text:
            return

        # Статус "печатает"
        await self.bot.send_chat_action(message.chat.id, action="typing")
        
        # Генерируем ответ
        response = await self.consciousness.generate_response(message.text)
        
        await message.answer(response)

    async def run(self):
        """Запуск поллинга"""
        print(f"[*] Telegram Bot запущен. Доступ разрешен только для ID: {config.ALLOWED_USER_ID}")
        await self.dp.start_polling(self.bot)