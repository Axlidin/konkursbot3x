from aiogram.filters import StateFilter
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from config import load_config
from aiogram import Router, F, types
from keyboards.default.admin_menu import admin_main_menu, superadmin_menu, konkurs_superadmin_menu
from keyboards.default.users import users_main_menu
from loader import db, bot
from states.superadmin import AddSuperadmin, RemoveSuperadmin, AddKonkurs, delKonkurs, Addkonkurs, Removekonkurs
from aiogram import Router, F, Bot
from aiogram.types import (Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
                           ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove)
from aiogram.fsm.context import FSMContext
from aiogram.enums.chat_member_status import ChatMemberStatus
from states.superadmin import AddChannel, delChannels, addBots, editChannels
from keyboards.default.admin_menu import admin_main_menu
from loader import db
from utils.functions import channels_keyboards, channelskeyboards, urls_keyboards, kokurskeyboards, konkursdelkeyboards

config = load_config()
router = Router()
router.message.filter(F.chat.type == 'private')
#####statistika
@router.message(F.text == "📊 Konkurs Statistika")
async def konkursnatijalari(message: Message):
    konkurs = await db.select_one_konkurs()
    if not konkurs:
        await message.answer("Hech qanday konkurs mavjud emas.")
        return
    ranking = await db.get_user_max_balances_ordered(konkurs['id'])
    text = f"<b>Konkurs Statistikasi:</b>\n"
    if ranking:
        text += "<b>Top 20ta foydalanuvchilar:</b>\n"
        for i, user in enumerate(ranking, 1):
            if not user['username']:
                username = user['full_name']
            else:
                username = f"@{user['username']}"
            text += f"{i}. {username} — {user['max_balance']} ball\n"
    else:
        text += "Hali hech kimda ball mavjud emas."

    await message.answer(text)

@router.message(F.text == "📊 Bot Statistika")
async def superadmin_function(message: Message):
    telegram_id = message.from_user.id
    check_admin = await db.see_konkursbot_admin(telegram_id)
    if telegram_id == 7915115546 or telegram_id == check_admin:
        users = await db.count_users()
        admins = await db.count_konkursbot_admin()
        channels = await db.count_konkursbot_kanallari()
        urls = await db.count_konkursbot_urls()
        konkurslar = await db.count_kokurslar_table()
        xabar = (f"<b>Statistika bo‘limi\n\n"
                 f"👑 Adminlar soni: {admins}\n"
                 f"👤 Foydalanuvchilar soni: {users}\n"
                 f"📡 Kanallar soni: {channels}\n"
                 f"🔗 Botlar/urllar soni: {urls}\n"
                 f"🎁 Konkurslar soni: {konkurslar}</b>")
        await message.answer(xabar)
####adminlar
@router.message(F.text == "👑 Adminlar")
async def superadmin_function(message: Message):
    tg_id = message.from_user.id
    if tg_id == 7915115546:
        superadmins = await db.select_all_superadmins()
        if superadmins:
            text = "📌 <b>Superadminlar:</b>\n\n"
            for admin in superadmins:
                text += f"🆔 {admin[0]} | {admin[1]} | {admin[2]}\n"
        else:
            text = "Hozirda Superadminlar mavjud emas."
        await message.answer(f"{text}\n\nAssalomu alaykum Admin, Superadminlar bo‘limiga xush kelibsiz",
                             reply_markup=superadmin_menu)

@router.message(F.text == "🔙 Asosiy menyu")
async def back_to_main_menu_function(message: types.Message):
    tg_id = message.from_user.id
    checkid = await db.see_konkursbot_admin(tg_id)
    if tg_id == 7915115546 or tg_id == checkid:
        await bot.send_message(tg_id, "<b>Asosiy saxifa</b>", reply_markup=admin_main_menu)

@router.message(F.text == "🛑 Bekor qilish", AddSuperadmin.fio)
@router.message(F.text == "🛑 Bekor qilish", AddSuperadmin.tg_id)
@router.message(F.text == "🛑 Bekor qilish", RemoveSuperadmin.fio)
async def cancel_handlerAdmins(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Bekor qilindi.\nBo‘limni tanlang!", reply_markup=superadmin_menu)

@router.message(F.text == "➖ Superadmin")
async def remove_admin(message: Message, state: FSMContext):
    tg_id = message.from_user.id
    if tg_id == 7915115546:
        adminsdb = await db.select_all_superadmins()
        keyboard = []
        for admin in adminsdb:
            keyboard.append([KeyboardButton(text=admin[1])])
        keyboard.append([KeyboardButton(text="🛑 Bekor qilish")])
        Mk = ReplyKeyboardMarkup(
            keyboard=keyboard,
            resize_keyboard=True,
            input_field_placeholder="Superadmin ismini tanlang"
        )
        await message.answer("Superadminning ismini tanlang yoki pastdagi tugmani bosing.", reply_markup=Mk)
        await state.set_state(RemoveSuperadmin.fio)
    else:
        await message.answer("⛔ Siz Admin emassiz!", reply_markup=admin_main_menu)

@router.message(RemoveSuperadmin.fio)
async def remove_superadmin_confirm(message: Message, state: FSMContext):
    fio = message.text
    checkadmin = await db.getnamekonkursbot_admin(fio)
    if checkadmin:
        await db.delete_konkursbot_admin_tg(int(checkadmin))
        await message.answer(f"{fio} Superadminlikdan o‘chirildi", reply_markup=admin_main_menu)
        try:
            await bot.send_message(chat_id=int(checkadmin), text="❌ Siz Superadminlikdan chiqarildingiz",
                                   reply_markup=ReplyKeyboardRemove())
        except Exception:
            await message.answer("❗ Bot Superadminga xabar yubora olmadi. Ehtimol u /start bosmagan.")
    else:
        await message.answer("❗ Superadmin topilmadi!", reply_markup=admin_main_menu)
    await state.clear()

@router.message(F.text == "➕ Superadmin")
async def add_superadmin(message: Message, state: FSMContext):
    if message.from_user.id == 7915115546:
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🛑 Bekor qilish")]
            ],
            resize_keyboard=True, input_field_placeholder="Superadmin FIO kiriting yoki pastdagi tugmani bosing"
        )
        await message.answer(
            "📝 Superadmin FIO kiriting yoki pastdagi tugmani bosing.",
            reply_markup=keyboard
        )
        await state.set_state(AddSuperadmin.fio)
    else:
        await message.answer("⛔ Siz admin emassiz!", reply_markup=admin_main_menu)

@router.message(AddSuperadmin.fio)
async def set_fio(message: Message, state: FSMContext):
    await state.update_data(fio=message.text)
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🛑 Bekor qilish")]
        ],
        resize_keyboard=True, input_field_placeholder="Superadmin Telegram ID raqamini kiriting yoki pastdagi tugmani bosing"
    )
    await message.answer("Superadmin Telegram ID raqamini kiriting:", reply_markup=keyboard)
    await state.set_state(AddSuperadmin.tg_id)

@router.message(AddSuperadmin.tg_id)
async def set_tg_id(message: Message, state: FSMContext):
    data = await state.get_data()
    fio = data.get("fio")
    tg_id = message.text
    check_admin = await db.getkonkursbot_admin_by_tgid(int(tg_id))
    if check_admin:
        await message.answer("⚠️ Ushbu Telegram ID allaqachon Superadmin ro‘yxatida mavjud.", reply_markup=admin_main_menu)
        await state.clear()
        return
    try:
        await db.add_konkursbot_admin(superadmin_fio=fio, telegram_id=int(tg_id))
        await message.answer("✅ Superadmin muvaffaqiyatli qo‘shildi.", reply_markup=admin_main_menu)
    except Exception:
        await message.answer("❗ Superadmin qo‘shishda xatolik yuz berdi.", reply_markup=admin_main_menu)
    try:
        await bot.send_message(chat_id=int(tg_id), text="🎉 Tabriklaymiz! Siz Superadmin bo‘ldingiz.", reply_markup=admin_main_menu)
    except:
        await message.answer("❗ Bot yangi Superadminga xabar yubora olmadi. Ehtimol u /start bosmagan.")
    await state.clear()


########## Majburiy obuna
# @router.message(F.text == "📢 Majburiy obunalar")
# async def majburiy_obuna(message: Message):
#     telegram_id = message.from_user.id
#     check_admin = await db.see_konkursbot_admin(telegram_id)
#     if telegram_id == 7915115546 or telegram_id == check_admin:
#         await message.answer("Majburiy obuna bo'limi:", reply_markup=ReplyKeyboardRemove())
#         channels_info = await db.select_all_konkursbot_kanallari()
#         url_info = await db.select_all_konkursbot_urls()
#         admin_msg = ""
#         if url_info:
#             admin_msg += "<b>Majburiy obuna url manzilari:</b>\n\n"
#             for num, info in enumerate(url_info, start=1):
#                 admin_msg += f"{num}) {info[1]}\n"
#         if channels_info:
#             admin_msg += "\n<b>Majburiy obuna kanallari:</b>\n\n"
#             for num, info in enumerate(channels_info, start=1):
#                 chat = await bot.get_chat(info['channel_id'])
#                 name = chat.title
#                 admin_msg += f"{num}) {name}\n"
#         if not url_info and not channels_info:
#             admin_msg += "Sizda hozirda majburiy obuna mavjud emas.\n"
#         await message.answer(text=admin_msg + "\nKerakli tugmalardan birini tanlang!",
#                              reply_markup= await channels_keyboards())
@router.message(F.text == "📢 Majburiy obunalar")
async def majburiy_obuna(message: Message):
    telegram_id = message.from_user.id
    check_admin = await db.see_konkursbot_admin(telegram_id)
    if telegram_id == 7915115546 or telegram_id == check_admin:
        await message.answer("Majburiy obuna bo'limi:", reply_markup=ReplyKeyboardRemove())
        channels_info = await db.select_all_konkursbot_kanallari()
        url_info = await db.select_all_konkursbot_urls()
        admin_msg = ""
        if url_info:
            admin_msg += "<b>Majburiy obuna url manzilari:</b>\n\n"
            for num, info in enumerate(url_info, start=1):
                admin_msg += f"{num}) {info[1]}\n"
        if channels_info:
            admin_msg += "\n<b>Majburiy obuna kanallari:</b>\n\n"
            for num, info in enumerate(channels_info, start=1):
                try:
                    chat = await bot.get_chat(info['channel_id'])
                    name = chat.title
                    admin_msg += f"{num}) {name}\n"
                except Exception:
                    await db.del_channel_url(info['channel_url'])
                    await message.answer(f"❌ Kanal link yaroqsiz va o‘chirildi: <code>{info['channel_url']}</code>")
        if not url_info and not channels_info:
            admin_msg += "Sizda hozirda majburiy obuna mavjud emas.\n"

        await message.answer(
            text=admin_msg + "\nKerakli tugmalardan birini tanlang!",
            reply_markup=await channels_keyboards()
        )


@router.callback_query(F.data == "home")
async def homeback(call: CallbackQuery):
    await call.message.edit_reply_markup()
    await bot.send_message(chat_id=call.from_user.id, text="Bo'limni tanlang!", reply_markup=admin_main_menu)


@router.message(F.text == "❌ Bekor qilish", StateFilter(AddChannel, editChannels))
async def add_channel_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Bekor qilindi!")
    await majburiy_obuna(message)
##add
@router.callback_query(F.data == "add_channel")
async def add_channel(call: CallbackQuery, state: FSMContext):
    await call.message.edit_reply_markup()
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Bekor qilish")
    markup = builder.as_markup(resize_keyboard=True,
                               input_field_placeholder="Kerakli ma'lumotni yuboring.")
    await call.message.answer("Kanalning url manzilini yuboring yoki <b>no</b> deb yuboring yoki 👇tugmani bosing.", reply_markup=markup)
    await state.set_state(AddChannel.channel_url)

@router.message(StateFilter(AddChannel.channel_url))
async def addchannel_url(message: Message, state: FSMContext):
    await state.update_data(channel_url=message.text)
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Bekor qilish")
    markup = builder.as_markup(resize_keyboard=True,
                               input_field_placeholder="Kerakli ma'lumotni yuboring.")
    await message.answer("Kanal id raqamini yuboring yoki 👇tugmani bosing.", reply_markup=markup)
    await state.set_state(AddChannel.channel_id)

@router.message(StateFilter(AddChannel.channel_id))
async def addchannel_id(message: Message, state: FSMContext):
    data = await state.get_data()
    try:
        chat_member = await bot.get_chat_member(chat_id=int(message.text), user_id=bot.id)
        if chat_member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR):
            await db.add_channel(
                channel_url=data['channel_url'],
                channel_id=int(message.text),
                telegram_id=message.from_user.id
            )
            await message.answer("✅ Bot admin bo'lgan kanal qo'shildi.")
            await majburiy_obuna(message)
            await state.clear()
        else:
            raise Exception("❌ Kanalda bot admin emas.")
    except Exception:
        builder = ReplyKeyboardBuilder()
        builder.button(text="❌ Bekor qilish")
        markup = builder.as_markup(resize_keyboard=True,
                                   input_field_placeholder="Kerakli ma'lumotni yuboring.")
        await message.answer("❌ Kanal topilmadi yoki bot admin emas.", reply_markup=markup)
##remve
@router.callback_query(F.data == "delete_channel")
async def delete_channel(call: CallbackQuery, state: FSMContext):
    tg_id = call.from_user.id
    check_superadmin = await db.see_konkursbot_admin(tg_id)
    if tg_id == check_superadmin:
        await call.message.edit_text(
            "Quyidagi kanallardan birini tanlang:",
            reply_markup=await channelskeyboards()
        )
        await state.set_state(delChannels.channel_id)

@router.callback_query(F.data.startswith("del^channel^"), StateFilter(delChannels.channel_id))
async def remove_channel(call: CallbackQuery, state: FSMContext):
    channel_id = call.data.split("^")[2]
    await db.del_channel_id(int(channel_id))
    await call.answer("✅ Kanal o'chirildi.", show_alert=True)
    await call.message.edit_text(
        "Quyidagi kanallardan birini tanlang:",
        reply_markup=await channelskeyboards()
    )
    await state.set_state(delChannels.channel_id)

###add bot urls
@router.callback_query(F.data == "add_bots")
async def add_bots_urls(call: CallbackQuery, state: FSMContext):
    await call.message.edit_reply_markup()
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Bekor qilish")
    markup = builder.as_markup(resize_keyboard=True,
                               input_field_placeholder="Kerakli ma'lumotni yuboring.")
    await call.message.answer(f"Kerakli url manzilini yuboringyoki 👇tugmani bosing.",
                              reply_markup=markup)
    await state.set_state(addBots.url)

@router.message(StateFilter(addBots.url))
async def add_bots_urls(message: Message, state: FSMContext):
    url = message.text
    if url.startswith('@'):
        url = url.replace('@', '')
    await db.add_konkursbot_urls(url, message.from_user.id)
    await message.answer("✅ Url maznili qo'shildi.", reply_markup=admin_main_menu)
    await state.clear()

###del bot urls
@router.callback_query(F.data == "delete_bots")
async def delete_bots_urls(call: CallbackQuery, state: FSMContext):
    await call.message.edit_text(
        "Quyidagi url manzillaridan birini tanlang:",
        reply_markup=await urls_keyboards()
    )
    await state.set_state(delChannels.channel_id)

@router.callback_query(F.data == "home", StateFilter(delChannels, addBots))
async def home(call: CallbackQuery, state: FSMContext):
    await call.message.edit_reply_markup()
    await bot.send_message(chat_id=call.from_user.id, text="Bo'limni tanlang!", reply_markup=admin_main_menu)
    await state.clear()

@router.callback_query(F.data.startswith("delbot^"), StateFilter(delChannels, addBots))
async def remove_bots_urls(call: CallbackQuery, state: FSMContext):
    url = call.data.split("^")[1]
    await db.del_konkursbot_urls_id(url)
    await call.answer("✅ Url maznili o'chirildi.", show_alert=True)
    await call.message.edit_text(
        "Quyidagi url manzillaridan birini tanlang:",
        reply_markup=await urls_keyboards()
    )
    await state.set_state(delChannels.channel_id)

#####konkurslar
@router.message(F.text == "🎉 Konkurslar")
async def konkurslar(message: Message):
    telegram_id = message.from_user.id
    check_admin = await db.see_konkursbot_admin(telegram_id)
    if telegram_id == 7915115546 or telegram_id == check_admin:
        await message.answer("Kokurslar bo'limi:", reply_markup=ReplyKeyboardRemove())
        konkurslar = await db.select_all_kokurslar_table()
        admin_msg = ""
        if konkurslar:
            admin_msg += "\n<b>Kokurslar ro'yhati:</b>\n\n"
            for num, info in enumerate(konkurslar, start=1):
                admin_msg += f"{num}) {info['channel_url']}\n"
        if not konkurslar:
            admin_msg += "Sizda hozirda konkurslar mavjud emas.\n"

        await message.answer(
            text=admin_msg + "\nKerakli tugmalardan birini tanlang!",
            reply_markup=await kokurskeyboards())
##add
@router.callback_query(F.data == "add_konkurs")
async def addkonkurs(call: CallbackQuery, state: FSMContext):
    await call.message.edit_reply_markup()
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Bekor qilish")
    markup = builder.as_markup(resize_keyboard=True,
                               input_field_placeholder="Kerakli ma'lumotni yuboring.")
    await call.message.answer("Konkur nomini kiriting yoki 👇tugmani bosing.", reply_markup=markup)
    await state.set_state(AddKonkurs.title)

@router.message(StateFilter(AddKonkurs.title))
async def addkonkurs_title(message: Message, state: FSMContext):
    await state.update_data(konkurs_title=message.text)
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Bekor qilish")
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.\nBo‘limni tanlang!", reply_markup=admin_main_menu)
        return
    markup = builder.as_markup(resize_keyboard=True,
                               input_field_placeholder="Kerakli ma'lumotni yuboring.")
    await message.answer("Konkursuchun maqsadini yuboring yoki 👇tugmani bosing.", reply_markup=markup)
    await state.set_state(AddKonkurs.maqsad)

@router.message(StateFilter(AddKonkurs.maqsad))
async def addkonkurs_title(message: Message, state: FSMContext):
    await state.update_data(konkurs_maqsad=message.text)
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Bekor qilish")
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.\nBo‘limni tanlang!", reply_markup=admin_main_menu)
        return
    markup = builder.as_markup(resize_keyboard=True,
                               input_field_placeholder="Kerakli ma'lumotni yuboring.")
    await message.answer("Konkurs uchun rasm yuboring yoki 👇tugmani bosing.", reply_markup=markup)
    await state.set_state(AddKonkurs.image)

@router.message(StateFilter(AddKonkurs.image))
async def addkonkurs_image(message: Message, state: FSMContext):
    await state.update_data(konkurs_image=message.photo[-1].file_id)
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Bekor qilish")
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.\nBo‘limni tanlang!", reply_markup=admin_main_menu)
        return
    markup = builder.as_markup(resize_keyboard=True,
                               input_field_placeholder="Kerakli ma'lumotni yuboring.")
    await message.answer("Konkurs haqida to'liq ma'lumot kiriting  yoki 👇tugmani bosing.", reply_markup=markup)
    await state.set_state(AddKonkurs.description)

@router.message(StateFilter(AddKonkurs.description))
async def addkonkurs_description(message: Message, state: FSMContext):
    await state.update_data(konkurs_description=message.text)
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Bekor qilish")
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.\nBo‘limni tanlang!", reply_markup=admin_main_menu)
        return
    markup = builder.as_markup(resize_keyboard=True,
                               input_field_placeholder="Kerakli ma'lumotni yuboring.")
    await message.answer("Kanalning url manzilini yuboring yoki 👇tugmani bosing.", reply_markup=markup)
    await state.set_state(AddKonkurs.channel_url)

@router.message(StateFilter(AddKonkurs.channel_url))
async def addkonkurs_url(message: Message, state: FSMContext):
    await state.update_data(konkurs_url=message.text)
    builder = ReplyKeyboardBuilder()
    builder.button(text="❌ Bekor qilish")
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.\nBo‘limni tanlang!", reply_markup=admin_main_menu)
        return
    markup = builder.as_markup(resize_keyboard=True,
                               input_field_placeholder="Kerakli ma'lumotni yuboring.")
    await message.answer("Ushbu konkursda nechta odam qo'shilsa maxfiy kanal linki beriladi?\n"
                         "👇 tugmani bosing.", reply_markup=markup)
    await state.set_state(AddKonkurs.count_permission)

@router.message(StateFilter(AddKonkurs.count_permission))
async def addkonkurs_permission(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.\nBo‘limni tanlang!", reply_markup=admin_main_menu)
        return
    data = await state.get_data()
    title = data.get("konkurs_title")
    maqsad = data.get("konkurs_maqsad")
    image = data.get("konkurs_image")
    description = data.get("konkurs_description")
    konkurs_url = data.get("konkurs_url")
    count_permission = message.text
    if count_permission.isdigit():
        try:
            await db.add_kokurslar_table(
                title=title,
                image=image,
                description=description,
                channel_url=konkurs_url,
                count_permission=int(count_permission),
                telegram_id=message.from_user.id,
                maqsad=maqsad
            )
        except Exception:
            pass
        await message.answer("✅ Konkurs qo'shildi.", reply_markup=admin_main_menu)
        await state.clear()
    else:
        await message.answer("❌ Kiritilgan qiymat son emas.")
##remve
@router.callback_query(F.data == "delete_konkurs")
async def deleteKONKURS(call: CallbackQuery, state: FSMContext):
    tg_id = call.from_user.id
    check_superadmin = await db.see_konkursbot_admin(tg_id)
    if tg_id == check_superadmin:
        await call.message.edit_text(
            "Quyidagi konkurslardan birini tanlang:",
            reply_markup=await konkursdelkeyboards()
        )
        await state.set_state(delKonkurs.channel_url)

@router.callback_query(F.data.startswith("del^konkurs^"), StateFilter(delKonkurs.channel_url))
async def remove_KONKURS(call: CallbackQuery, state: FSMContext):
    channel_id = call.data.split("^")[2]
    await db.del_kokurslar_table_id(int(channel_id))
    await call.answer("✅ Konkurs o'chirildi.", show_alert=True)
    await call.message.edit_text(
        "Quyidagi kanallardan birini tanlang:",
        reply_markup=await konkursdelkeyboards()
    )
    await state.set_state(delKonkurs.channel_url)
###sovgalar
####adminlar
@router.message(F.text == "🎁 Sovg'alar")
async def sovgalar_function(message: Message):
    telegram_id = message.from_user.id
    check_admin = await db.see_konkursbot_admin(telegram_id)
    if telegram_id == 7915115546 or telegram_id == check_admin:
        superadmins = await db.select_all_kokurslar_table()
        gifts = await db.select_one_konkurs_present()
        botinfo = await bot.get_me()
        if not gifts:
            await message.answer("Hozirda konkurs uchun Sovg'alar mavjud emas.")
        else:
            await message.answer(f"<b>{gifts['gift']}\n\n</b>"
                                 f"@{botinfo.username}")
        if superadmins:
            text = "📌 <b>Konkurslar:</b>\n\n"
            for admin in superadmins:
                text += f"🆔 {admin[0]} | {admin['title']} | {admin['count_permission']}(ta odam maxfiyli link uchun)\n"
            await message.answer(f"{text}\n\nAssalomu alaykum Admin, Konkurslar bo‘limiga xush kelibsiz",
                                 reply_markup=konkurs_superadmin_menu)
        else:
            texter = "Hozirda Konkurslar mavjud emas.\nAvval konkurs yarating kegin sovg'alar bo'limi ishlaydi"
            await message.answer(texter, reply_markup=admin_main_menu)

    else:
        gifts = await db.select_one_konkurs_present()
        botinfo = await bot.get_me()
        if not gifts:
            await message.answer("Hozirda konkurs uchun Sovg'alar mavjud emas.", reply_markup=users_main_menu)
        else:
            await message.answer(f"<b>{gifts['gift']}\n\n</b>"
                                 f"@{botinfo.username}", reply_markup=users_main_menu)


@router.message(F.text == "🛑 Bekor qilish", Addkonkurs.gifts)
@router.message(F.text == "🛑 Bekor qilish", Removekonkurs.konkursid)
async def cancelkonkurs_handlerAdmins(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Bekor qilindi.\nBo‘limni tanlang!", reply_markup=konkurs_superadmin_menu)

@router.message(F.text == "➖ Sovg'alar")
async def remove_konkursgifts(message: Message, state: FSMContext):
    telegram_id = message.from_user.id
    check_admin = await db.see_konkursbot_admin(telegram_id)
    if telegram_id == 7915115546 or telegram_id == check_admin:
        konkurspresent = await db.select_one_konkurs_present()
        adminsdb = await db.get_konkurs_title_by_present_id(konkurspresent['id'])
        keyboard = []
        keyboard.append([KeyboardButton(text=adminsdb)])
        keyboard.append([KeyboardButton(text="🛑 Bekor qilish")])
        Mk = ReplyKeyboardMarkup(
            keyboard=keyboard,
            resize_keyboard=True,
            input_field_placeholder="Konkurs nomini tanlang"
        )
        await message.answer("Konkurs nomini tanlang yoki pastdagi tugmani bosing.", reply_markup=Mk)
        await state.set_state(Removekonkurs.konkursid)
    else:
        await message.answer("⛔ Siz Admin emassiz!", reply_markup=admin_main_menu)

@router.message(Removekonkurs.konkursid)
async def remove_konkursgifts_confirm(message: Message, state: FSMContext):
    konkursid = await db.get_present_id_by_konkurs_title(message.text)
    if konkursid:
        await db.delete_konkurs_present_by_id(int(konkursid))
        await message.answer(f"{message.text} Konkurs uchun sovg'alar o‘chirildi",
                             reply_markup=admin_main_menu)
    else:
        await message.answer(f"❗ {message.text} Konkurs uchun sovg'alar topilmadi!", reply_markup=admin_main_menu)
    await state.clear()

@router.message(F.text == "➕ Sovg'alar")
async def add_superadmin(message: Message, state: FSMContext):
    telegram_id = message.from_user.id
    check_admin = await db.see_konkursbot_admin(telegram_id)
    if telegram_id == 7915115546 or telegram_id == check_admin:
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [
                    KeyboardButton(text="🛑 Bekor qilish"),
                ]
            ],
            resize_keyboard=True, input_field_placeholder="Konkurs uchun sovg'alarni kiriting yoki pastdagi tugmani bosing"
        )
        await message.answer(
            "📝 Konkurs uchun sovg'alarni kiriting yoki pastdagi tugmani bosing.",
            reply_markup=keyboard
        )
        await state.set_state(Addkonkurs.gifts)
    else:
        await message.answer("⛔ Siz admin emassiz!", reply_markup=admin_main_menu)

@router.message(Addkonkurs.gifts)
async def set_tg_id(message: Message, state: FSMContext):
    gifts = message.text
    konkurs_id = await db.select_one_konkurs()
    try:
        await db.add_konkurs_present(
            konkurs_id=konkurs_id['id'],
            gift=gifts
        )
        await message.answer("✅ Sovg'alar muvaffaqiyatli qo‘shildi.", reply_markup=admin_main_menu)
    except Exception:
        await message.answer("❗ Sovg'alar qo‘shishda xatolik yuz berdi.", reply_markup=admin_main_menu)
    await state.clear()
