import asyncio
from aiogram import Router, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from keyboards.default.admin_menu import admin_main_menu
from loader import bot, db
router = Router()
router.message.filter(F.chat.type == 'private')

class SendPost(StatesGroup):
    confirm = State()
    text = State()
    photo = State()
    document = State()
    video = State()

@router.message(F.text == "📨 Xabar yuborish")
async def start_sendpost(message: types.Message, state: FSMContext):

    if message.from_user.id != 7915115546:
        return await message.answer("❌ Buning uchun sizga ruxsat berilmagan.")
    await message.answer("📨 Xabaringizni kiriting:", reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(SendPost.text)

@router.message(SendPost.text)
async def save_text(message: types.Message, state: FSMContext):
    await state.update_data(text=message.html_text)
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📷 Rasm", callback_data="add_photo"),
         InlineKeyboardButton(text="📄 Hujjat", callback_data="add_doc")],
        [InlineKeyboardButton(text="🎥 Video", callback_data="add_video")],
        [InlineKeyboardButton(text="📤 Yuborish", callback_data="next_send")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_send")]
    ])
    await message.answer(message.text, reply_markup=markup)

@router.callback_query(F.data == "cancel_send")
async def cancel_post(call: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await call.message.delete()
    await call.message.answer("🚫 Xabar yuborish bekor qilindi.", reply_markup=admin_main_menu)

async def send_to_all(users, content_type, data):
    tasks = []
    for user in users:
        uid = user["telegram_id"]
        try:
            if content_type == "text":
                tasks.append(bot.send_message(chat_id=uid, text=data["text"], parse_mode="HTML"))
            elif content_type == "photo":
                tasks.append(bot.send_photo(chat_id=uid, photo=data["photo"], caption=data["text"], parse_mode="HTML"))
            elif content_type == "document":
                tasks.append(bot.send_document(chat_id=uid, document=data["document"], caption=data["text"], parse_mode="HTML"))
            elif content_type == "video":
                tasks.append(bot.send_video(chat_id=uid, video=data["video"], caption=data["text"], parse_mode="HTML"))
        except Exception:
            continue
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return sum(1 for r in results if not isinstance(r, Exception))

@router.callback_query(F.data == "next_send")
async def send_text_post(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    users = await db.select_all_users()
    await call.message.delete()
    count = await send_to_all(users, "text", data)
    await call.message.answer(f"✅ Xabar {count} ta foydalanuvchiga yuborildi.", reply_markup=admin_main_menu)
    await state.clear()

@router.callback_query(F.data == "add_photo")
async def ask_photo(call: types.CallbackQuery, state: FSMContext):
    await call.message.delete()
    await call.message.answer("📷 Rasm yuboring:")
    await state.set_state(SendPost.photo)

@router.message(SendPost.photo, F.photo)
async def receive_photo(message: types.Message, state: FSMContext):
    await state.update_data(photo=message.photo[-1].file_id)
    data = await state.get_data()
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 Yuborish", callback_data="next_photo")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_send")]
    ])
    await message.answer_photo(photo=data["photo"], caption=data["text"], reply_markup=markup)

@router.callback_query(F.data == "next_photo")
async def send_photo_post(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    users = await db.select_all_users()
    await call.message.delete()
    count = await send_to_all(users, "photo", data)
    await call.message.answer(f"✅ Rasm {count} ta foydalanuvchiga yuborildi.", reply_markup=admin_main_menu)
    await state.clear()

@router.callback_query(F.data == "add_doc")
async def ask_document(call: types.CallbackQuery, state: FSMContext):
    await call.message.delete()
    await call.message.answer("📄 Hujjat yuboring:")
    await state.set_state(SendPost.document)

@router.message(SendPost.document, F.document)
async def receive_document(message: types.Message, state: FSMContext):
    await state.update_data(document=message.document.file_id)
    data = await state.get_data()
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 Yuborish", callback_data="next_doc")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_send")]
    ])
    await message.answer_document(document=data['document'], caption=data['text'], reply_markup=markup)

@router.callback_query(F.data == "next_doc")
async def send_doc_post(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    users = await db.select_all_users()
    await call.message.delete()
    count = await send_to_all(users, "document", data)
    await call.message.answer(f"✅ Hujjat {count} ta foydalanuvchiga yuborildi.", reply_markup=admin_main_menu)
    await state.clear()

@router.callback_query(F.data == "add_video")
async def ask_video(call: types.CallbackQuery, state: FSMContext):
    await call.message.delete()
    await call.message.answer("🎥 Video yuboring:")
    await state.set_state(SendPost.video)

@router.message(SendPost.video, F.video)
async def receive_video(message: types.Message, state: FSMContext):
    await state.update_data(video=message.video.file_id)
    data = await state.get_data()
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 Yuborish", callback_data="next_video")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_send")]
    ])
    await message.answer_video(video=data['video'], caption=data['text'], reply_markup=markup)

@router.callback_query(F.data == "next_video")
async def send_video_post(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    users = await db.select_all_users()
    await call.message.delete()
    count = await send_to_all(users, "video", data)
    await call.message.answer(f"✅ Video {count} ta foydalanuvchiga yuborildi.", reply_markup=admin_main_menu)
    await state.clear()
