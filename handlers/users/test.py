# @router.message(CommandStart())
# async def start_handler(message: types.Message):
#     tg_id = message.from_user.id
#     full_name = message.from_user.full_name
#     username = message.from_user.username or ""
#
#     # Adminmi?
#     is_admin = await db.see_konkursbot_admin(tg_id)
#     if tg_id == 7915115546 or is_admin:
#         await message.answer("Asosiy menyu", reply_markup=admin_main_menu)
#         return
#
#     # Hozirgi konkurs
#     current_konkurs = await db.select_one_konkurs()
#     if not current_konkurs:
#         await message.answer("❗️Hozircha hech qanday konkurs mavjud emas.")
#         return
#
#     konkurs_id = current_konkurs["id"]
#
#     # Baza: Umumiy foydalanuvchilarda bormi?
#     user_exists = await db.see_users(tg_id)
#
#     if not user_exists:
#         # Yangi foydalanuvchi — asosiy user bazasiga qo‘shamiz
#         await db.add_konkursbot_user(
#             telegram_id=tg_id,
#             full_name=full_name,
#             username=username
#         )
#
#     # Foydalanuvchi bu konkursda bor yoki yo‘qligini tekshiramiz
#     already_in_konkurs = await db.check_user_in_konkurs(konkurs_id, tg_id)
#
#     if already_in_konkurs:
#         await message.answer("Asosiy menyu", reply_markup=users_main_menu)
#         return
#
#     # Referalni ajratib olish
#     referal_id = None
#     if message.text.startswith("/start ") and message.text[7:].isdigit():
#         referal_id = int(message.text[7:])
#         if referal_id == tg_id:
#             await message.answer("❗️Siz o'zingizning havolangiz orqali ro'yxatdan o'ta olmaysiz.")
#             return
#
#     # Bu konkursga userni qo‘shish
#     await db.insert_konkurs_user_referral(
#         konkurs_id=konkurs_id,
#         user_id=tg_id,
#         referal_id=referal_id
#     )
#
#     # Referalga ball berish (agar mavjud bo‘lsa)
#     if referal_id:
#         await db.increment_user_balance(konkurs_id, referal_id, 1)
#         balance = await db.get_user_balance(konkurs_id, referal_id)
#         permissions_count = await db.count_permission(konkurs_id)
#         if balance == permissions_count:
#             pass
#         try:
#             await bot.send_message(
#                 referal_id,
#                 f"🎉 Sizning havolangiz orqali yangi foydalanuvchi ro'yxatdan o'tdi!"
#                 f"\n💰 Balansingizga 1 ball qo‘shildi.\n\n"
#                 f"Jami ballaringiz: {balance}"
#             )
#         except Exception:
#             pass
#
#     await message.answer("Asosiy menyu", reply_markup=users_main_menu)
#
#
# @router.message(CommandStart())
# async def start_handler(message: types.Message):
#     tg_id = message.from_user.id
#     full_name = message.from_user.full_name
#     username = message.from_user.username or ""
#     unique_ref_code = str(tg_id)
#     bots_insta = await db.get_kuynavo_bot_url()
#     channels = await db.get_channels_info()
#     is_admin = await db.see_konkursbot_admin(tg_id)
#     if tg_id == 7915115546 or is_admin:
#         await message.answer("Asosiy menyu", reply_markup=admin_main_menu)
#         return
#     check_button = await build_subscription_keyboard(bots_insta, unique_ref_code, channels)
#     if check_button.inline_keyboard:
#         await message.answer(
#             "Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling:",
#             reply_markup=check_button,
#             disable_web_page_preview=True
#         )
#         return
#     current_konkurs = await db.select_one_konkurs()
#     if not current_konkurs:
#         await message.answer("❗️Hozircha hech qanday konkurs mavjud emas.")
#         return
#
#     konkurs_id = current_konkurs["id"]
#     user_exists = await db.see_users(tg_id)
#
#     if not user_exists:
#         await db.add_konkursbot_user(
#             telegram_id=tg_id,
#             full_name=full_name,
#             username=username
#         )
#
#     already_in_konkurs = await db.check_user_in_konkurs(konkurs_id, tg_id)
#     if already_in_konkurs:
#         await message.answer("Asosiy menyu", reply_markup=users_main_menu)
#         return
#
#     referal_id = None
#     if message.text.startswith("/start ") and message.text[7:].isdigit():
#         referal_id = int(message.text[7:])
#         if referal_id == tg_id:
#             await message.answer("❗️Siz o'zingizning havolangiz orqali ro'yxatdan o'ta olmaysiz.")
#             return
#
#     await db.insert_konkurs_user_referral(
#         konkurs_id=konkurs_id,
#         user_id=tg_id,
#         referal_id=referal_id
#     )
#
#     if referal_id:
#         await db.increment_user_balance(konkurs_id, referal_id, 1)
#         balance = await db.get_user_balance(konkurs_id, referal_id)
#         permissions_count = await db.count_permission(konkurs_id)
#
#         if balance == permissions_count:
#             pass  # Agar kerak bo'lsa maxsus shartlar
#
#         try:
#             await bot.send_message(
#                 referal_id,
#                 f"🎉 Sizning havolangiz orqali yangi foydalanuvchi ro'yxatdan o'tdi!\n"
#                 f"💰 Balansingizga 1 ball qo‘shildi.\n\n"
#                 f"Jami ballaringiz: {balance}"
#             )
#         except Exception:
#             pass
#
#     await message.answer("Asosiy menyu", reply_markup=users_main_menu)
#
#
# @router.callback_query(F.data == 'checksubs')
# async def checker(call: CallbackQuery):
#     await call.answer()
#     tg_id = call.from_user.id
#     channels = await db.get_channels_info()
#     all_subscribed = True
#     result = ""
#     not_joined_channels = []
#
#     await call.message.edit_reply_markup()
#
#     for channel in channels:
#         try:
#             chat = await bot.get_chat(channel["channel_id"])
#             name = chat.title
#
#             if channel["channel_url"] != "no":
#                 is_member = await db.check_user_channels(tg_id, int(channel["channel_id"]))
#             else:
#                 is_member = await subscription.check(user_id=tg_id, channel=channel["channel_id"])
#
#             if is_member:
#                 result += f"✅ <b>{name}</b> kanaliga obuna bo'lgansiz.\n"
#             else:
#                 all_subscribed = False
#                 result += f"❌ <b>{name}</b> kanaliga obuna bo'lmagansiz.\n"
#                 if channel["channel_url"] != "no":
#                     invite_link = channel["channel_url"]
#                 else:
#                     try:
#                         invite_link = await chat.export_invite_link()
#                     except Exception:
#                         invite_link = "https://t.me/" + chat.username if chat.username else "❌ Link mavjud emas"
#
#                 not_joined_channels.append((name, invite_link))
#         except Exception as e:
#             #print('xato', e)
#             await bot.send_message(7915115546, f"{channel['channel_id']} kanalda bot admin emas.")
#             continue
#
#     await call.message.answer(result, disable_web_page_preview=True)
#
#     if not all_subscribed:
#         await call.message.answer("Iltimos, obuna bo'ling:", reply_markup=await build_failed_check_keyboard(not_joined_channels))
#     else:
#         is_admin = await db.see_konkursbot_admin(tg_id)
#         if tg_id == 7915115546 or is_admin:
#             await call.message.answer("Assalomu alaykum, Admin! Xush kelibsiz!", reply_markup=admin_main_menu)
#         else:
#             await call.message.answer("Xush kelibsiz!", reply_markup=users_main_menu)
