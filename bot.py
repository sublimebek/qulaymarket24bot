"""
🛒 SUPERMARKET BOT
Professional Telegram Bot for Supermarket Management
"""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

import config
from database.engine import init_db
from handlers import (
    start_router, customer_router, cart_router, order_router,
    admin_router, product_admin_router, analytics_router, staff_router,
)
from middlewares.auth import AuthMiddleware
from middlewares.throttle import ThrottlingMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)


async def main():
    logger.info("🚀 Supermarket Bot ishga tushmoqda...")

    await init_db()
    logger.info("✅ Database tayyor")

    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    dp = Dispatcher(storage=MemoryStorage())

    # Middlewares
    dp.message.middleware(ThrottlingMiddleware())
    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())

    # Routers — order matters!
    # Admin routers first (they have IsAdmin filter)
    dp.include_router(start_router)
    dp.include_router(staff_router)          # broadcast + order management
    dp.include_router(product_admin_router)  # product/category management
    dp.include_router(analytics_router)      # analytics
    dp.include_router(admin_router)          # admin panel base
    dp.include_router(cart_router)           # cart
    dp.include_router(order_router)          # ordering
    dp.include_router(customer_router)       # catalog, search, discounts

    # Drop pending updates
    await bot.delete_webhook(drop_pending_updates=True)

    logger.info("✅ Bot tayyor! Foydalanuvchilarni kutmoqda...")
    logger.info(f"👑 Admin IDs: {config.ADMIN_IDS}")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
