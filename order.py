from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.engine import AsyncSessionLocal
from services.db_service import (
    get_cart, create_order, get_orders_by_user,
    clear_cart, get_user
)
from keyboards import confirm_order_kb, main_menu_kb
from locales.uz import TEXTS
import config

router = Router()

PICKUP_LABELS = {
    "pickup_30min": "30 daqiqada",
    "pickup_1h": "1 soatda",
    "pickup_2h": "2 soatda",
    "pickup_today": "Bugun kechqurun",
    "pickup_tomorrow": "Ertaga",
}

STATUS_LABELS = {
    "pending": TEXTS["status_pending"],
    "preparing": TEXTS["status_preparing"],
    "ready": TEXTS["status_ready"],
    "completed": TEXTS["status_completed"],
    "cancelled": TEXTS["status_cancelled"],
}


@router.callback_query(F.data.startswith("pickup_"))
async def choose_pickup(callback: CallbackQuery, state: FSMContext):
    pickup_key = callback.data
    pickup_label = PICKUP_LABELS.get(pickup_key, pickup_key)
    user_id = callback.from_user.id

    async with AsyncSessionLocal() as session:
        items = await get_cart(session, user_id)

    if not items:
        await callback.answer(TEXTS["cart_empty"], show_alert=True)
        return

    # Build order summary
    items_text = ""
    total = 0
    for item in items:
        p = item.product
        price = p.discount_price if p.discount_price else p.price
        item_sum = price * item.quantity
        total += item_sum
        items_text += f"• {p.name_uz} × {item.quantity} = {item_sum:,.0f} so'm\n"

    await state.update_data(pickup=pickup_label)

    text = TEXTS["order_confirm"].format(
        items=items_text,
        total=total,
        pickup=pickup_label
    )

    await callback.message.edit_text(text, reply_markup=confirm_order_kb())
    await callback.answer()


@router.callback_query(F.data == "confirm_order")
async def confirm_order(callback: CallbackQuery, state: FSMContext, bot: Bot):
    user_id = callback.from_user.id
    data = await state.get_data()
    pickup = data.get("pickup", "Aniqlanmagan")

    async with AsyncSessionLocal() as session:
        items = await get_cart(session, user_id)
        if not items:
            await callback.answer("Savat bo'sh!", show_alert=True)
            return

        order = await create_order(session, user_id, items, pickup)
        user = await get_user(session, user_id)
        await clear_cart(session, user_id)

    await state.clear()

    # Notify customer
    await callback.message.edit_text(
        TEXTS["order_placed"].format(code=order.code, pickup=pickup)
    )

    # Build items text for admin
    items_text = ""
    total = order.total_price

    async with AsyncSessionLocal() as session:
        from services.db_service import get_order
        full_order = await get_order(session, order.id)
        for oi in full_order.items:
            items_text += f"• {oi.product.name_uz} × {oi.quantity} = {oi.price * oi.quantity:,.0f} so'm\n"

    # Notify admins
    admin_text = TEXTS["new_order_admin"].format(
        code=order.code,
        name=user.full_name if user else "Noma'lum",
        phone=user.phone if user else "—",
        pickup=pickup,
        items=items_text,
        total=total
    )

    from keyboards import admin_order_kb
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id,
                admin_text,
                reply_markup=admin_order_kb(order.id, "pending")
            )
        except Exception:
            pass

    await callback.answer()


@router.callback_query(F.data == "cancel_order")
async def cancel_order_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(TEXTS["order_cancelled"])
    await callback.answer()


@router.message(F.text == TEXTS["btn_my_orders"])
async def my_orders(message: Message):
    user_id = message.from_user.id
    async with AsyncSessionLocal() as session:
        orders = await get_orders_by_user(session, user_id)

    if not orders:
        await message.answer(TEXTS["my_orders_empty"])
        return

    text = TEXTS["my_orders_header"]
    for o in orders:
        status_label = STATUS_LABELS.get(o.status, o.status)
        text += TEXTS["order_row"].format(
            code=o.code,
            status=status_label,
            total=o.total_price,
            date=o.created_at.strftime("%d.%m %H:%M")
        )

    await message.answer(text)
