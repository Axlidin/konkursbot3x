import asyncio

from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from loader import bot, db
from utils import subscription


async def build_subscription_keyboard(bots_insta: list, unique_ref_code: str, channels: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    if bots_insta:
        for bots in bots_insta:
            if 'instagram' in bots['channel_url']:
                builder.button(
                    text="🔔 Obuna bo'ling",
                    url=bots['channel_url']
                )
            else:
                bot_url = f"https://t.me/{bots['channel_url']}?start={unique_ref_code}"
                if bot_url.startswith("https://t.me/"):
                    builder.button(
                        text="🔔 Obuna bo'ling",
                        url=bot_url
                    )

    for channel in channels:
        chat = await bot.get_chat(channel["channel_id"])
        name = chat.title
        if channel["channel_url"] != "no":
            invite_link = channel["channel_url"]
            print('invite_link', invite_link)
        else:
            try:
                invite_link = await chat.export_invite_link()
            except Exception:
                invite_link = "https://t.me/" + chat.username if chat.username else "❌ Link mavjud emas"

        builder.button(
            text=name,
            url=invite_link
        )

    # Obunani tekshirish tugmasi
    builder.button(
        text="✅ Obunani tekshirish",
        callback_data='checksubs'
    )

    # Har bir tugma yangi qatorda bo'lishi uchun adjust(1)
    builder.adjust(1)
    return builder.as_markup()

async def build_failed_check_keyboard(not_joined_channels: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for name, invite_link in not_joined_channels:
        builder.button(
            text=name,
            url=invite_link
        )

    builder.button(
        text="✅ Obunani tekshirish",
        callback_data='checksubs'
    )

    builder.adjust(1)
    return builder.as_markup()

async def build_subscription_keyboardmid(user_id: int, channels: list) -> tuple[str, InlineKeyboardMarkup, bool]:
    lines = ["Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:\n"]
    keyboard = InlineKeyboardBuilder()
    all_joined = True

    for channel in channels:
        try:
            if channel['channel_url'] != 'no':
                status = await db.check_user_channels(user_id, int(channel['channel_id']))
                chat = await bot.get_chat(channel["channel_id"])
                name = chat.title
                if status:
                    lines.append(f"✅ <b>{name}</b> kanaliga obuna bo'lgansiz.")
                else:
                    lines.append(f"❌ <b>{name}</b> kanaliga obuna bo'lmagansiz.")
                    keyboard.row(InlineKeyboardButton(text=f"🔔 {name}", url=channel['channel_url']))
                    all_joined = False
            else:
                status = await subscription.check(user_id=user_id, channel=channel['channel_id'])
                chat = await bot.get_chat(channel['channel_id'])
                name = chat.title
                if status:
                    lines.append(f"✅ <b>{name}</b> kanaliga obuna bo'lgansiz.")
                else:
                    invite_link = await chat.export_invite_link()
                    lines.append(f"❌ <b>{name}</b> kanaliga obuna bo'lmagansiz.")
                    keyboard.row(InlineKeyboardButton(text=f"🔔 {name}", url=invite_link))
                    all_joined = False
            await asyncio.sleep(0.3)

        except Exception:
            continue

    # "Obunani tekshirish" tugmasini ham alohida qatorga joylaymiz
    keyboard.row(InlineKeyboardButton(text="✅ Obunani tekshirish", callback_data="checksubs"))

    result = "\n".join(lines)
    return result, keyboard.as_markup(), all_joined
