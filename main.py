import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN

from handlers import registration, medical, quizzes, user_stats, library, admin
from utils.throttling import ThrottlingMiddleware

# Initialize logging
logging.basicConfig(level=logging.INFO, stream=sys.stdout)

# Initialize Dispatcher and Bot
dp = Dispatcher(storage=MemoryStorage())
dp.message.middleware(ThrottlingMiddleware(time_limit=1))

# Include Routers
dp.include_router(admin.router) # Admin is first for command priority
dp.include_router(registration.router)
dp.include_router(quizzes.router)
dp.include_router(user_stats.router)
dp.include_router(library.router)
dp.include_router(medical.router)

async def main():
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped.")
    except Exception as e:
        print(f"Error starting bot: {e}")
