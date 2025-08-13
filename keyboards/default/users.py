from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

users_main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="👥 Referallar"),
            KeyboardButton(text="🎁 Sovg'alar"),
        ],
        [
            KeyboardButton(text="🌟 Ballarim"),
            KeyboardButton(text="📊 Konkurs Statistika"),
        ],
    ],
    resize_keyboard=True,
    input_field_placeholder="Foydalanuvchi funksiyasi"
)