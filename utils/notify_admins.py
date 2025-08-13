from aiogram import Bot
from config import load_config

config = load_config()

async def notify_admins(bot: Bot):
    for admin_id in config.admins:
        try:
            await bot.send_message(admin_id, "✅ Bot ishga tushdi!")
        except Exception:
            pass
            #print(f"[XATO] Adminga xabar yuborilmadi: {admin_id} - {e}")
