from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.engine import AsyncSessionLocal
from services.db_service import (
    get_categories, get_products_by_category, get_product,
    search_products, get_discount_products, add_to_cart, get_cart
)
from keyboards import (
    categories_kb, products_kb, product_detail_kb,
    search_results_kb, main_menu_kb, back_kb
)
from states import SearchStates
from locales.uz import TEXTS

router = Router()


# ============ CATALOG ============

@router.message(F.text == TEXTS["btn_catalog"])
async def show_catalog(message: Message):
    async with AsyncSessionLocal() as session:
        categories = await get_categories(session)

    if not categories:
        await message.answer(TEXTS["no_categories"])
        return

    await message.answer(TEXTS["choose_category"], reply_markup=categories_kb(categories))


@router.callback_query(F.data == "catalog")
async def catalog_callback(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        categories = await get_categories(session)

    await callback.message.edit_text(
        TEXTS["choose_category"],
        reply_markup=categories_kb(categories)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("cat_"))
async def show_products(callback: CallbackQuery):
    cat_id = int(callback.data.split("_")[1])
    async with AsyncSessionLocal() as session:
        category = await session.get(type(None), cat_id)
        products = await get_products_by_category(session, cat_id)

        from database.models import Category
        from sqlalchemy import select
        cat_result = await session.execute(
            select(Category).where(Category.id == cat_id)
        )
        cat = cat_result.scalar_one_or_none()

    cat_name = f"{cat.emoji} {cat.name_uz}" if cat else "Mahsulotlar"

    if not products:
        await callback.message.edit_text(
            TEXTS["no_products"],
            reply_markup=back_kb()
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        TEXTS["choose_product"].format(category=cat_name),
        reply_markup=products_kb(products, cat_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("prod_"))
async def show_product_detail(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id

    async with AsyncSessionLocal() as session:
        product = await get_product(session, product_id)
        cart = await get_cart(session, user_id)
        cart_product_ids = [item.product_id for item in cart]

    if not product:
        await callback.answer("❌ Mahsulot topilmadi", show_alert=True)
        return

    in_cart = product_id in cart_product_ids

    discount_text = ""
    if product.discount_price and product.discount_price > 0:
        discount_text = f"\n🔥 Aksiya narxi: <b>{product.discount_price:,.0f} so'm</b>"
        display_price = product.discount_price
    else:
        display_price = product.price

    desc_text = f"\n📝 {product.description}" if product.description else ""

    text = TEXTS["product_card"].format(
        name=product.name_uz,
        price=display_price,
        discount=discount_text,
        qty=product.quantity,
        desc=desc_text
    )

    if product.image_url:
        try:
            await callback.message.answer_photo(
                photo=product.image_url,
                caption=text,
                reply_markup=product_detail_kb(product_id, in_cart)
            )
            await callback.message.delete()
        except Exception:
            await callback.message.edit_text(text, reply_markup=product_detail_kb(product_id, in_cart))
    else:
        await callback.message.edit_text(text, reply_markup=product_detail_kb(product_id, in_cart))

    await callback.answer()


@router.callback_query(F.data.startswith("addcart_"))
async def add_to_cart_callback(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id

    async with AsyncSessionLocal() as session:
        product = await get_product(session, product_id)
        if not product or product.quantity == 0:
            await callback.answer(TEXTS["out_of_stock"], show_alert=True)
            return
        added = await add_to_cart(session, user_id, product_id)

    if added:
        await callback.answer(
            f"✅ {product.name_uz} savatga qo'shildi!",
            show_alert=True
        )
        # Update button
        try:
            await callback.message.edit_reply_markup(
                reply_markup=product_detail_kb(product_id, in_cart=True)
            )
        except Exception:
            pass
    else:
        await callback.answer(TEXTS["already_in_cart"], show_alert=True)


# ============ SEARCH ============

@router.message(F.text == TEXTS["btn_search"])
async def start_search(message: Message, state: FSMContext):
    await message.answer(TEXTS["search_prompt"])
    await state.set_state(SearchStates.waiting_query)


@router.message(SearchStates.waiting_query)
async def do_search(message: Message, state: FSMContext):
    query = message.text.strip()
    await state.clear()

    async with AsyncSessionLocal() as session:
        products = await search_products(session, query)

    if not products:
        await message.answer(
            TEXTS["no_search_results"].format(query=query),
            reply_markup=main_menu_kb()
        )
        return

    await message.answer(
        TEXTS["search_results"].format(query=query),
        reply_markup=search_results_kb(products)
    )


# ============ DISCOUNTS ============

@router.message(F.text == TEXTS["btn_discounts"])
async def show_discounts(message: Message):
    async with AsyncSessionLocal() as session:
        products = await get_discount_products(session)

    if not products:
        await message.answer(TEXTS["no_discounts"])
        return

    text = TEXTS["discounts_header"]
    for p in products:
        text += TEXTS["discount_item"].format(
            name=p.name_uz,
            old=p.price,
            new=p.discount_price
        )

    await message.answer(text, reply_markup=search_results_kb(products))
