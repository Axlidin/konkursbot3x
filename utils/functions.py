from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from loader import db, bot


async def channelskeyboards():
    builder = InlineKeyboardBuilder()
    buttons = await db.select_all_konkursbot_kanallari()
    for channel in buttons:
        chat = await bot.get_chat(channel['channel_id'])
        builder.button(text=chat.title, callback_data=f"del^channel^{channel['channel_id']}")
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(
            text="🏠 asosiy oyna",
            callback_data="home"
        )
    )
    return builder.as_markup()

async def urls_keyboards():
    builder = InlineKeyboardBuilder()
    buttons = await db.select_all_konkursbot_urls()
    for channel in buttons:
        builder.button(text=channel['channel_url'], callback_data=f"delbot^{channel['channel_url']}")
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(
            text="🏠 asosiy oyna",
            callback_data="home"
        )
    )
    return builder.as_markup()

async def channels_keyboards():
    builder = InlineKeyboardBuilder()

    buttons = [
        ("➕ Kanal", "add_channel"),
        ("➖ Kanal", "delete_channel"),
        ("➕ Bot&Insta", "add_bots"),
        ("➖ Bot&Insta", "delete_bots"),
    ]
    for text, callback in buttons:
        builder.button(text=text, callback_data=callback)
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(
            text="🏠 Home",
            callback_data="home"
        )
    )
    return builder.as_markup()

async def kokurskeyboards():
    builder = InlineKeyboardBuilder()

    buttons = [
        ("➕ konkurs", "add_konkurs"),
        ("➖ konkurs", "delete_konkurs"),
    ]
    for text, callback in buttons:
        builder.button(text=text, callback_data=callback)
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(
            text="🏠 Home",
            callback_data="home"
        )
    )
    return builder.as_markup()

async def konkursdelkeyboards():
    builder = InlineKeyboardBuilder()
    buttons = await db.select_all_kokurslar_table()
    for channel in buttons:
        builder.button(text=channel['title'], callback_data=f"del^konkurs^{channel['id']}")
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(
            text="🏠 asosiy oyna",
            callback_data="home"
        )
    )
    return builder.as_markup()

async def accep_urlchannel(url):
    builder = InlineKeyboardBuilder()
    builder.adjust(1)
    builder.row(
        InlineKeyboardButton(
            text="Maxfiy linkni qabul qilish",
            url=url
        )
    )
    return builder.as_markup()
