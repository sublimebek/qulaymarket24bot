from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Filter
from aiogram.fsm.context import FSMContext

from database.engine import AsyncSessionLocal
from services.db_service import get_active_orders, get_order, update_order_status, get_all_users
from keyboards import admin_orders_list_kb, admin_order_kb, admin_menu_kb
from states import BroadcastStates
from locales.uz import TEXTS

router = Router()


class IsAdmin(Filter):
    async def __call__(self, event, is_admin=False) -> bool:
        return is_admin


router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())

STATUS_LABELS = {
    "pending": TEXTS["status_pending"],
    "preparing": TEXTS["status_preparing"],
    "ready": TEXTS["status_ready"],
    "completed": TEXTS["status_completed"],
    "cancelled": TEXTS["status_cancelled"],
}


# ============ ORDERS ============

@router.message(F.text == TEXTS["btn_admin_orders"])
async def admin_orders(message: Message):
    async with AsyncSessionLocal() as session:
        orders = await get_active_orders(session)

    if not orders:
        await message.answer(TEXTS["no_active_orders"])
        return

    await message.answer(
        f"📋 <b>Faol buyurtmalar ({len(orders)} ta):</b>",
        reply_markup=admin_orders_list_kb(orders)
    )


@router.callback_query(F.data == "admin_orders")
async def admin_orders_callback(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        orders = await get_active_orders(session)

    if not orders:
        await callback.message.edit_text(TEXTS["no_active_orders"])
        await callback.answer()
        return

    await callback.message.edit_text(
        f"📋 <b>Faol buyurtmalar ({len(orders)} ta):</b>",
        reply_markup=admin_orders_list_kb(orders)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_order_"))
async def admin_order_detail(callback: CallbackQuery):
    order_id = int(callback.data.split("_")[2])
    async with AsyncSessionLocal() as session:
        order = await get_order(session, order_id)

    if not order:
        await callback.answer("Buyurtma topilmadi", show_alert=True)
        return

    items_text = ""
    for oi in order.items:
        items_text += f"• {oi.product.name_uz} × {oi.quantity} = {oi.price * oi.quantity:,.0f} so'm\n"

    text = TEXTS["order_detail"].format(
        code=order.code,
        name=order.user.full_name if order.user else "—",
        phone=order.user.phone if order.user else "—",
        pickup=order.pickup_time,
        items=items_text,
        total=order.total_price,
        date=order.created_at.strftime("%d.%m.%Y %H:%M")
    )

    await callback.message.edit_text(
        text,
        reply_markup=admin_order_kb(order_id, order.status)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("order_status_"))
async def change_order_status(callback: CallbackQuery, bot: Bot):
    parts = callback.data.split("_")
    order_id = int(parts[2])
    new_status = parts[3]

    async with AsyncSessionLocal() as session:
        order = await update_order_status(session, order_id, new_status)
        if not order:
            await callback.answer("Buyurtma topilmadi", show_alert=True)
            return

        user = order.user

    status_label = STATUS_LABELS.get(new_status, new_status)
    await callback.message.edit_text(
        f"✅ Buyurtma #{order.code} holati: <b>{status_label}</b>",
        reply_markup=admin_order_kb(order_id, new_status)
    )
    await callback.answer(f"Status: {status_label}")

    # Notify customer
    if user and new_status == "ready":
        try:
            await bot.send_message(
                user.telegram_id,
                TEXTS["order_ready_notif"].format(code=order.code)
            )
        except Exception:
            pass
    elif user and new_status == "cancelled":
        try:
            await bot.send_message(
                user.telegram_id,
                f"❌ Buyurtmangiz #{order.code} bekor qilindi. Savollar uchun do'konga murojaat qiling."
            )
        except Exception:
            pass
    elif user and new_status == "preparing":
        try:
            await bot.send_message(
                user.telegram_id,
                f"👨‍🍳 Buyurtmangiz #{order.code} tayyorlanmoqda..."
            )
        except Exception:
            pass


# ============ BROADCAST ============

@router.message(F.text == TEXTS["btn_admin_broadcast"])
async def broadcast_start(message: Message, state: FSMContext):
    await message.answer(TEXTS["ask_broadcast"])
    await state.set_state(BroadcastStates.waiting_message)


@router.message(BroadcastStates.waiting_message)
async def broadcast_send(message: Message, state: FSMContext, bot: Bot):
    await state.clear()

    async with AsyncSessionLocal() as session:
        users = await get_all_users(session)

    sent = 0
    for user in users:
        try:
            await bot.send_message(user.telegram_id, message.text)
            sent += 1
        except Exception:
            pass

    await message.answer(
        TEXTS["broadcast_sent"].format(count=sent),
        reply_markup=admin_menu_kb()
    )
