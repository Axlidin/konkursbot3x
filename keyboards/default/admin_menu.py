from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

admin_main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="👑 Adminlar"),
            KeyboardButton(text="📢 Majburiy obunalar"),
        ],
        [
            KeyboardButton(text="📊 Bot Statistika"),
            KeyboardButton(text="🎉 Konkurslar"),
        ],
        [
            KeyboardButton(text="📊 Konkurs Statistika"),
            KeyboardButton(text="🎁 Sovg'alar"),
        ],
        [
            KeyboardButton(text="📨 Xabar yuborish"),
        ],
    ],
    resize_keyboard=True,
    input_field_placeholder="Admin panel funksiyasi"
)


superadmin_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="➕ Superadmin"),
            KeyboardButton(text="➖ Superadmin")
        ],
        [KeyboardButton(text="🔙 Asosiy menyu")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Superadmin menyusi"
)

konkurs_superadmin_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="➕ Sovg'alar"),
            KeyboardButton(text="➖ Sovg'alar")
        ],
        [KeyboardButton(text="🔙 Asosiy menyu")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Superadmin menyusi"
)