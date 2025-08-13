from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from typing import Callable, Awaitable, Dict, Any
import time

class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate_limit: int = 1):
        super().__init__()
        self.rate_limit = rate_limit
        self.last_time = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        user = data.get("event_from_user")
        if user:
            user_id = user.id
            now = time.time()

            if user_id in self.last_time:
                if now - self.last_time[user_id] < self.rate_limit:
                    return  # Skip handling (throttling)

            self.last_time[user_id] = now

        return await handler(event, data)
