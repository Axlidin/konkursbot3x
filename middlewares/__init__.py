from aiogram import Dispatcher
from .check_sub import BigBrother
from .throttling import ThrottlingMiddleware

__all__ = ["BigBrother", "ThrottlingMiddleware", "setup_middlewares"]

def setup_middlewares(dp: Dispatcher):
    dp.message.middleware(BigBrother())
    dp.callback_query.middleware(BigBrother())
