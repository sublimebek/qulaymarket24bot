from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Filter

from database.engine import AsyncSessionLocal
from services.db_service import get_analytics, get_all_users
from keyboards import admin_menu_kb
from locales.uz import TEXTS

router = Router()


class IsAdmin(Filter):
    async def __call__(self, event, is_admin=False) -> bool:
        return is_admin


router.message.filter(IsAdmin())


@router.message(F.text == TEXTS["btn_admin_analytics"])
async def show_analytics(message: Message):
    async with AsyncSessionLocal() as session:
        data = await get_analytics(session)

    text = TEXTS["analytics"].format(**data)
    await message.answer(text)


@router.message(F.text == TEXTS["btn_admin_broadcast"])
async def broadcast_prompt(message: Message):
    from states import BroadcastStates
    from aiogram.fsm.context import FSMContext
    # This is handled in staff.py
    await message.answer(TEXTS["ask_broadcast"])
