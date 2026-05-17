from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Filter
from aiogram.fsm.context import FSMContext

import config
from locales.uz import TEXTS
from keyboards import admin_menu_kb, main_menu_kb

router = Router()


class IsAdmin(Filter):
    async def __call__(self, event, is_admin=False) -> bool:
        return is_admin


# Apply admin filter to all handlers in this router
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


@router.message(F.text.in_([
    TEXTS["btn_admin_products"],
    TEXTS["btn_admin_orders"],
    TEXTS["btn_admin_analytics"],
    TEXTS["btn_admin_categories"],
    TEXTS["btn_admin_low_stock"],
    TEXTS["btn_admin_broadcast"],
    "⚙️ Admin Panel",
]))
async def admin_panel_redirect(message: Message):
    # This will be handled by specific routers
    # Here we just show admin panel if they send unknown admin button
    pass


@router.message(F.text == "🏠 Asosiy menyu")
async def back_to_customer_menu(message: Message, db_user=None):
    await message.answer(TEXTS["main_menu"], reply_markup=main_menu_kb())


@router.callback_query(F.data == "admin_panel")
async def admin_panel_callback(callback: CallbackQuery, db_user=None):
    name = db_user.full_name if db_user else "Admin"
    await callback.message.edit_text(
        TEXTS["admin_panel"].format(name=name)
    )
    await callback.answer()
