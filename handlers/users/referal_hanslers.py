from aiogram.filters import StateFilter
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from config import load_config
from aiogram import Router, F, types
from keyboards.default.admin_menu import admin_main_menu, superadmin_menu
from loader import db, bot
from states.superadmin import AddSuperadmin, RemoveSuperadmin, AddKonkurs, delKonkurs
from aiogram import Router, F, Bot
from aiogram.types import (Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
                           ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove)
from aiogram.fsm.context import FSMContext
from aiogram.enums.chat_member_status import ChatMemberStatus
from states.superadmin import AddChannel, delChannels, addBots, delbot_urls, editChannels
from keyboards.default.admin_menu import admin_main_menu
from loader import db
from utils.functions import channels_keyboards, channelskeyboards, urls_keyboards, kokurskeyboards, konkursdelkeyboards

config = load_config()
router = Router()

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

@router.message(F.text == "👥 Referallar")
async def referallar(message: Message):
    xabar = ""
    ref = await db.select_one_konkurs()
    bot_info = await bot.get_me()
    tg_id = message.from_user.id
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])

    if ref:
        xabar += (f"{ref['maqsad'].capitalize()}\n\n"
                  f"#{ref['title']} bepul loyihasi:\n\n"
                  f"{ref['description']}\n\n"
                  f"Konkursda qatnashish uchun quyidagi havola orqali ro'yxatdan o'ting 👇\n"
                  f"https://t.me/{bot_info.username}?start={tg_id}")
        button = InlineKeyboardButton(
            text=f"🔥Ishtirok etish🔥",
            url=f"https://t.me/{bot_info.username}?start={tg_id}"
        )
        keyboard.inline_keyboard.append([button])

        await message.answer_photo(photo=ref['image'],
                                   caption=xabar, reply_markup=keyboard)
        permissions_count = await db.count_permission(ref['id'])
        await message.answer(f"👆 Bu postda sizning shaxsiy linkingiz joylashgan.\n\n"
                             f"Yuqoridagi postni do'stlaringizga tarqating, ular sizning linkingizni bosib botga start berishi va telegram kanallarga obuna bo'lishi kerak ‼️\n\n"
                             f"Agar {permissions_count} ta do'st taklif qilsangiz bot avtomatik link beradi ✅")

@router.message(F.text == "🌟 Ballarim")
async def ballarim(message: Message):
    tg_id = message.from_user.id
    balance = await db.get_user_balanceby(tg_id)
    if balance is None:
        balance = 0

    await message.answer(f"🌟 Sizning ballaringiz: {balance} ball")

