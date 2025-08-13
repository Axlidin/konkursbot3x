import asyncio

from aiogram import Router, types, F
from aiogram.filters import CommandStart
from aiogram.types import ChatJoinRequest, CallbackQuery

from keyboards.default.admin_menu import admin_main_menu
from keyboards.default.users import users_main_menu
from keyboards.inline.check_subscription import build_subscription_keyboard, build_failed_check_keyboard
from loader import db, bot
from utils import subscription
from utils.functions import accep_urlchannel


from aiogram import types, F
from aiogram.types import CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

router = Router()
router.message.filter(F.chat.type == 'private')
class ReferralState(StatesGroup):
    waiting_subscription = State()

@router.message(CommandStart())
async def start_handler(message: types.Message, state: FSMContext):
    tg_id = message.from_user.id
    full_name = message.from_user.full_name
    username = message.from_user.username or ""
    unique_ref_code = str(tg_id)
    bots_insta = await db.get_kuynavo_bot_url()
    channels = await db.get_channels_info()
    is_admin = await db.see_konkursbot_admin(tg_id)
    if tg_id == 7915115546 or is_admin:
        await message.answer("Asosiy menyu", reply_markup=admin_main_menu)
        return
    await message.answer("<b>Assalomu alaykum! \nKonkursga qo‘shilmoqchi bo‘lsangiz, Telegram username'ingiz borligiga ishonch hosil qiling 😊</b>")
    # userni bazaga yozish va check qlish
    user_exists = await db.see_users(tg_id)
    if not user_exists:
        await db.add_konkursbot_user(
            telegram_id=tg_id,
            full_name=full_name,
            username=username
        )
    if message.text.startswith("/start ") and message.text[7:].isdigit():
        referal_id = int(message.text[7:])
        if referal_id == tg_id:
            await message.answer("❗️Siz o'zingizning havolangiz orqali ro'yxatdan o'ta olmaysiz.")
            return
        await state.set_state(ReferralState.waiting_subscription)
        await state.update_data(referal_id=referal_id)
        await db.save_temp_referral(tg_id, referal_id)
        referal_id = await db.get_temp_referral(tg_id)

    # OBUNA TEKSHIRISH
    ##kanallar borligini tekshirish
    kanal = await db.select_all_konkursbot_kanallari()
    boturls = await db.get_kuynavo_bot_url()
    if kanal or boturls:
        check_button = await build_subscription_keyboard(bots_insta, unique_ref_code, channels)
        if check_button.inline_keyboard:
            await message.answer(
                "Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:",
                reply_markup=check_button,
                disable_web_page_preview=True
            )
            return

    current_konkurs = await db.select_one_konkurs()
    if not current_konkurs:
        await message.answer("❗️Hozircha hech qanday konkurs mavjud emas.")
        return

    konkurs_id = current_konkurs["id"]
    user_exists = await db.see_users(tg_id)
    if not user_exists:
        await db.add_konkursbot_user(
            telegram_id=tg_id,
            full_name=full_name,
            username=username
        )

    already_in_konkurs = await db.check_user_in_konkurs(konkurs_id, tg_id)
    if not already_in_konkurs:
        await db.insert_konkurs_user_referral(
            konkurs_id=konkurs_id,
            user_id=tg_id,
            referal_id=referal_id
        )
        if referal_id:
            await db.increment_user_balance(konkurs_id, referal_id, 1)
            balance = await db.get_user_balance(konkurs_id, referal_id)
            url_ = await db.get_kokurslar_table()
            permissions_count = await db.count_permission(konkurs_id)

            try:

                await bot.send_message(
                    referal_id,
                    f"🎉 Sizning havolangiz orqali yangi foydalanuvchi ro'yxatdan o'tdi!\n"
                    f"💰 Balansingizga 1 ball qo‘shildi.\n\n"
                    f"Jami ballaringiz: {balance}"
                )

                if permissions_count == balance:
                    await bot.send_message(chat_id=referal_id,
                                           text=f"🎉 Tabriklayman! Sizga maxfiy kanal havolasi yuborildi!\n\n",
                                           reply_markup=await accep_urlchannel(url_))
            except Exception:
                pass

    await message.answer("Asosiy menyu", reply_markup=users_main_menu)

@router.callback_query(F.data == 'checksubs')
async def checker(call: CallbackQuery, state: FSMContext):
    await call.answer()
    tg_id = call.from_user.id
    channels = await db.get_channels_info()
    all_subscribed = True
    not_joined_channels = []

    await call.message.edit_reply_markup()

    result = ""
    for channel in channels:
        try:
            chat = await bot.get_chat(channel["channel_id"])
            name = chat.title

            if channel["channel_url"] != "no":
                is_member = await db.check_user_channels(tg_id, int(channel["channel_id"]))
            else:
                is_member = await subscription.check(user_id=tg_id, channel=channel["channel_id"])

            if is_member:
                result += f"✅ <b>{name}</b> kanaliga obuna bo'lgansiz.\n"
            else:
                all_subscribed = False
                result += f"❌ <b>{name}</b> kanaliga obuna bo'lmagansiz.\n"
                if channel["channel_url"] != "no":
                    invite_link = channel["channel_url"]
                else:
                    try:
                        invite_link = await chat.export_invite_link()
                    except Exception:
                        invite_link = "https://t.me/" + chat.username if chat.username else "❌ Link mavjud emas"
                not_joined_channels.append((name, invite_link))
                await asyncio.sleep(0.3)
        except Exception:
            continue
    await call.message.answer(result, disable_web_page_preview=True)

    if not all_subscribed:
        await call.message.answer(
            "Iltimos, obuna bo'ling:",
            reply_markup=await build_failed_check_keyboard(not_joined_channels)
        )
        return

    # OBUNA TEKSHIRISH MUVAFFAQIYATLI => REFERALNI ISHLATAMIZ
    data = await state.get_data()

    current_konkurs = await db.select_one_konkurs()
    if not current_konkurs:
        await call.message.answer("❗️Hozircha hech qanday konkurs mavjud emas.")
        return

    konkurs_id = current_konkurs["id"]
    user_exists = await db.see_users(tg_id)

    if not user_exists:
        full_name = call.from_user.full_name
        username = call.from_user.username or ""
        await db.add_konkursbot_user(
            telegram_id=tg_id,
            full_name=full_name,
            username=username
        )

    already_in_konkurs = await db.check_user_in_konkurs(konkurs_id, tg_id)
    referal_id = data.get("referal_id")
    if not referal_id:
        referal_id = await db.get_temp_referral(tg_id)
    if not already_in_konkurs:
        await db.insert_konkurs_user_referral(
            konkurs_id=konkurs_id,
            user_id=tg_id,
            referal_id=referal_id
        )

        if referal_id:
            await db.increment_user_balance(konkurs_id, referal_id, 1)
            balance = await db.get_user_balance(konkurs_id, referal_id)
            tg_id = call.from_user.id
            url_ = await db.get_kokurslar_table()
            permissions_count = await db.count_permission(konkurs_id)
            try:
                await bot.send_message(
                    referal_id,
                    f"🎉 Sizning havolangiz orqali yangi foydalanuvchi ro'yxatdan o'tdi!\n"
                    f"💰 Balansingizga 1 ball qo‘shildi.\n\n"
                    f"Jami ballaringiz: {balance}"
                )

                if permissions_count == balance:
                    await bot.send_message(chat_id=referal_id,
                                           text=f"🎉 Tabriklayman! Sizga maxfiy kanal havolasi yuborildi!\n\n",
                                           reply_markup=await accep_urlchannel(url_))
            except Exception:
                pass

    await state.clear()
    try:
        await db.delete_temp_referral(tg_id)
    except Exception:
        pass
    is_admin = await db.see_konkursbot_admin(tg_id)
    if tg_id == 7915115546 or is_admin:
        await call.message.answer("Assalomu alaykum, Admin! Xush kelibsiz!", reply_markup=admin_main_menu)
    else:
        await call.message.answer("Xush kelibsiz!", reply_markup=users_main_menu)


@router.chat_join_request()
async def chat_join_request_handler(update: ChatJoinRequest) -> None:
    channels = await db.get_channels_info()
    for channel in channels:
        if int(channel['channel_id']) == update.chat.id:
            await db.add_joined_request(
                user_id=update.from_user.id,
                channel_id=update.chat.id
            )
