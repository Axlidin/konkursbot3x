from loader import dp, bot, db
from utils.set_bot_commands import set_default_commands
from handlers.users import start, help, adminhandler, sendpost, referal_hanslers
from handlers.errors import error_handler
from utils.notify_admins import notify_admins
from utils.logging import setup_logger
from middlewares import setup_middlewares  # 🔁 Qo‘shildi

setup_logger()

import logging
import asyncio

async def main():
    logging.info("✅ Bot ishga tushdi...")
    await set_default_commands(bot)

    # 🔁 Middleware larni birinchi bo'lib ro'yxatdan o'tkazamiz
    setup_middlewares(dp)

    # 🔁 Router larni qo‘shamiz
    dp.include_router(adminhandler.router)
    dp.include_router(start.router)
    dp.include_router(help.router)
    dp.include_router(sendpost.router)
    dp.include_router(referal_hanslers.router)
    dp.include_router(error_handler.router)
    try:
        await db.connect()
        await db.create_table_konkursbot_users()
        await db.create_table_konkursbot_admin()
        await db.create_table_konkursbot_kanallari()
        await db.create_table_konkursbot_urls()
        await db.create_table_kokurslar_table()
        await db.create_table_konkurs_presents()
        await db.create_table_konkurs_user_referrals()
        await db.create_table_konkursbot_joinedrequest()
        await db.create_table_temp_referral()

        await notify_admins(bot)

        # 🔁 Endi pollingni boshlaymiz
        await dp.start_polling(bot)

    except Exception:
        logging.exception("Bot ishlash jarayonida xatolik yuz berdi:")
    finally:
        await db.close()
        await bot.session.close()
        logging.info("❎ Bot ishni yakunladi")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.warning("Dastur foydalanuvchi tomonidan to‘xtatildi (Ctrl+C).")
