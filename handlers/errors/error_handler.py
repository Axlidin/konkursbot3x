import logging
import traceback
from aiogram import Router
from aiogram.types import ErrorEvent
from aiogram.exceptions import (
    TelegramAPIError,
    TelegramBadRequest,
    TelegramUnauthorizedError,
    TelegramForbiddenError,
    TelegramRetryAfter,
)

router = Router()

@router.error()
async def errors_handler(event: ErrorEvent):
    exception = event.exception
    update = event.update

    # Aniq Exceptionlar
    if isinstance(exception, TelegramUnauthorizedError):
        logging.warning(f"🔒 Unauthorized: {exception}")
        return

    if isinstance(exception, TelegramForbiddenError):
        logging.warning(f"🚫 Forbidden: {exception}")
        return

    if isinstance(exception, TelegramRetryAfter):
        logging.warning(f"⏳ RetryAfter: {exception}")
        return

    if isinstance(exception, TelegramBadRequest):
        msg = str(exception).lower()

        if "message is not modified" in msg:
            logging.warning("✏️ Message is not modified")
            return

        if "can't parse entities" in msg:
            logging.warning("⚠️ Can't parse entities")
            return

        if "message text is empty" in msg:
            logging.warning("📭 Message text is empty")
            return

        if "message to delete not found" in msg:
            logging.warning("📭 Message to delete not found")
            return

        if "message can't be deleted" in msg or "message can't be deleted" in msg:
            logging.warning("🗑️ Message can't be deleted")
            return

        logging.warning(f"❗ TelegramBadRequest: {exception}")
        return

    if isinstance(exception, TelegramAPIError):
        logging.warning(f"📡 TelegramAPIError: {exception}")
        return

    # To‘liq traceback log
    tb = exception.__traceback__
    while tb and tb.tb_next:
        tb = tb.tb_next
    file_path = tb.tb_frame.f_code.co_filename if tb else "unknown"
    line_no = tb.tb_lineno if tb else "?"
    err_type = type(exception).__name__

    logging.error(
        f"🔥 Unexpected error:\n"
        f"{file_path}:{line_no} - {err_type}: {exception}\n"
        f"Update: {update}"
    )

    traceback_str = ''.join(traceback.format_exception(type(exception), exception, exception.__traceback__))
    logging.error(traceback_str)
