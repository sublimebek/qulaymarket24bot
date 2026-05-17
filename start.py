from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from database.engine import AsyncSessionLocal
from services.db_service import get_user, create_user
from keyboards import main_menu_kb, phone_kb, admin_menu_kb
from states import RegisterStates
from locales.uz import TEXTS
import config

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db_user=None):
    await state.clear()
    if db_user:
        # Already registered
        if message.from_user.id in config.ADMIN_IDS or db_user.is_admin:
            await message.answer(
                TEXTS["admin_panel"].format(name=db_user.full_name),
                reply_markup=admin_menu_kb()
            )
        else:
            await message.answer(
                TEXTS["main_menu"],
                reply_markup=main_menu_kb()
            )
        return

    await message.answer(TEXTS["welcome"])
    await message.answer(TEXTS["ask_name"])
    await state.set_state(RegisterStates.waiting_name)


@router.message(RegisterStates.waiting_name)
async def got_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2:
        await message.answer("❌ Ism juda qisqa. Iltimos, to'liq ismingizni kiriting:")
        return
    await state.update_data(name=name)
    await message.answer(TEXTS["ask_phone"], reply_markup=phone_kb())
    await state.set_state(RegisterStates.waiting_phone)


@router.message(RegisterStates.waiting_phone, F.contact)
async def got_phone_contact(message: Message, state: FSMContext):
    phone = message.contact.phone_number
    await finish_registration(message, state, phone)


@router.message(RegisterStates.waiting_phone, F.text)
async def got_phone_text(message: Message, state: FSMContext):
    phone = message.text.strip()
    if not any(c.isdigit() for c in phone):
        await message.answer("❌ Noto'g'ri raqam. Iltimos, telefon raqamingizni yuboring:")
        return
    await finish_registration(message, state, phone)


async def finish_registration(message: Message, state: FSMContext, phone: str):
    data = await state.get_data()
    name = data.get("name", message.from_user.full_name)

    is_admin = message.from_user.id in config.ADMIN_IDS

    async with AsyncSessionLocal() as session:
        user = await create_user(
            session,
            telegram_id=message.from_user.id,
            full_name=name,
            phone=phone,
            is_admin=is_admin
        )

    await state.clear()
    await message.answer(
        TEXTS["registered"].format(name=name),
        reply_markup=admin_menu_kb() if is_admin else main_menu_kb()
    )

    if is_admin:
        await message.answer(
            TEXTS["admin_panel"].format(name=name),
            reply_markup=admin_menu_kb()
        )
    else:
        await message.answer(TEXTS["main_menu"], reply_markup=main_menu_kb())


@router.callback_query(F.data == "back_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext, db_user=None, is_admin=False):
    await state.clear()
    await callback.message.delete()
    if is_admin:
        await callback.message.answer(
            TEXTS["admin_panel"].format(name=db_user.full_name if db_user else "Admin"),
            reply_markup=admin_menu_kb()
        )
    else:
        await callback.message.answer(TEXTS["main_menu"], reply_markup=main_menu_kb())
    await callback.answer()
