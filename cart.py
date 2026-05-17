from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database.engine import AsyncSessionLocal
from services.db_service import get_cart, update_cart_item, clear_cart
from keyboards import cart_kb, main_menu_kb, pickup_kb
from locales.uz import TEXTS

router = Router()


async def render_cart_text(items: list) -> str:
    if not items:
        return TEXTS["cart_empty"]

    text = TEXTS["cart_header"]
    total = 0
    for item in items:
        p = item.product
        price = p.discount_price if p.discount_price else p.price
        item_sum = price * item.quantity
        total += item_sum
        text += TEXTS["cart_item"].format(
            name=p.name_uz,
            qty=item.quantity,
            sum=item_sum
        )
    text += TEXTS["cart_total"].format(total=total)
    return text


@router.message(F.text == TEXTS["btn_cart"])
async def show_cart(message: Message):
    user_id = message.from_user.id
    async with AsyncSessionLocal() as session:
        items = await get_cart(session, user_id)

    if not items:
        await message.answer(TEXTS["cart_empty"])
        return

    text = await render_cart_text(items)
    await message.answer(text, reply_markup=cart_kb(items))


@router.callback_query(F.data == "go_cart")
async def go_cart_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    async with AsyncSessionLocal() as session:
        items = await get_cart(session, user_id)

    if not items:
        await callback.message.edit_text(TEXTS["cart_empty"])
        await callback.answer()
        return

    text = await render_cart_text(items)
    await callback.message.edit_text(text, reply_markup=cart_kb(items))
    await callback.answer()


@router.callback_query(F.data.startswith("cart_plus_"))
async def cart_plus(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[2])
    user_id = callback.from_user.id

    async with AsyncSessionLocal() as session:
        # Check stock
        from services.db_service import get_product
        product = await get_product(session, product_id)
        cart = await get_cart(session, user_id)
        cart_item = next((i for i in cart if i.product_id == product_id), None)

        if cart_item and product and cart_item.quantity >= product.quantity:
            await callback.answer("❌ Omborda yetarli mahsulot yo'q!", show_alert=True)
            return

        await update_cart_item(session, user_id, product_id, +1)
        items = await get_cart(session, user_id)

    text = await render_cart_text(items)
    try:
        await callback.message.edit_text(text, reply_markup=cart_kb(items))
    except Exception:
        pass
    await callback.answer()


@router.callback_query(F.data.startswith("cart_minus_"))
async def cart_minus(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[2])
    user_id = callback.from_user.id

    async with AsyncSessionLocal() as session:
        await update_cart_item(session, user_id, product_id, -1)
        items = await get_cart(session, user_id)

    if not items:
        await callback.message.edit_text(TEXTS["cart_empty"])
        await callback.answer()
        return

    text = await render_cart_text(items)
    try:
        await callback.message.edit_text(text, reply_markup=cart_kb(items))
    except Exception:
        pass
    await callback.answer()


@router.callback_query(F.data == "clear_cart")
async def clear_cart_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    async with AsyncSessionLocal() as session:
        await clear_cart(session, user_id)

    await callback.message.edit_text(TEXTS["cart_cleared"])
    await callback.answer("🗑 Savat tozalandi")


@router.callback_query(F.data == "checkout")
async def checkout(callback: CallbackQuery):
    user_id = callback.from_user.id
    async with AsyncSessionLocal() as session:
        items = await get_cart(session, user_id)

    if not items:
        await callback.answer(TEXTS["cart_empty"], show_alert=True)
        return

    await callback.message.edit_text(
        TEXTS["choose_pickup"],
        reply_markup=pickup_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "noop")
async def noop(callback: CallbackQuery):
    await callback.answer()
