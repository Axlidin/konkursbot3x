from aiogram import Router, types, F
from aiogram.filters import Command

router = Router()
router.message.filter(F.chat.type == 'private')

@router.message(Command("help"))
async def help_handler(message: types.Message):
    await message.answer("Yordam uchun bu yerga yozing...")
