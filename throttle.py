import time
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message

RATE_LIMIT = 1.0  # seconds between messages


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self):
        self.user_times: Dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if isinstance(event, Message):
            user_id = event.from_user.id
            now = time.time()
            last = self.user_times.get(user_id, 0)
            if now - last < RATE_LIMIT:
                return  # Ignore too-fast messages
            self.user_times[user_id] = now
        return await handler(event, data)
