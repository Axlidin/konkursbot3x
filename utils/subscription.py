from typing import Union
from aiogram.types import ChatMember
from aiogram.enums.chat_member_status import ChatMemberStatus
from loader import bot


async def check(user_id: int, channel: Union[int, str]) -> bool:
    member: ChatMember = await bot.get_chat_member(chat_id=channel, user_id=user_id)
    return member.status in [
        ChatMemberStatus.MEMBER,
        ChatMemberStatus.CREATOR,
        ChatMemberStatus.ADMINISTRATOR,
    ]
