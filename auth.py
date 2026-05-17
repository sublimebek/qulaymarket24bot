from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from database.engine import AsyncSessionLocal
from database.models import User
from sqlalchemy import select
import config


class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = None
        if isinstance(event, (Message, CallbackQuery)):
            tg_user = event.from_user
            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    select(User).where(User.telegram_id == tg_user.id)
                )
                user = result.scalar_one_or_none()

        data["db_user"] = user
        data["is_admin"] = (
            user is not None and user.is_admin
        ) or (
            event.from_user.id in config.ADMIN_IDS if hasattr(event, "from_user") else False
        )
        return await handler(event, data)
