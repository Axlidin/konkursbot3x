from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject
from typing import Callable, Dict, Any, Awaitable, Union

from loader import bot, db
from keyboards.inline.check_subscription import build_subscription_keyboardmid


class BigBrother(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: Union[Message, CallbackQuery],
        data: Dict[str, Any]
    ) -> Any:
        user_id = None
        message = None

        if isinstance(event, Message):
            message = event
            if message.text and (message.text.startswith("/start") or message.text.startswith("/help")):
                return await handler(event, data)
            user_id = message.from_user.id

        elif isinstance(event, CallbackQuery):
            if event.data == "checksubs":
                return await handler(event, data)
            user_id = event.from_user.id
            message = event.message

        if not user_id:
            return await handler(event, data)

        # Superadmin tekshiruvi
        if await db.see_konkursbot_admin(user_id):
            return await handler(event, data)

        # Obuna tekshiruvi
        channels = await db.get_channels_info()
        result, inline_kb, is_subscribed = await build_subscription_keyboardmid(user_id, channels)

        if not is_subscribed:
            await message.answer(result, disable_web_page_preview=True, reply_markup=inline_kb)
            # raise CancelHandler()
            return

        return await handler(event, data)
