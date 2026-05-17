from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Filter
from aiogram.fsm.context import FSMContext

from database.engine import AsyncSessionLocal
from services.db_service import (
    get_categories, get_all_products, get_product, create_product,
    update_product, delete_product, create_category, get_low_stock_products
)
from keyboards import (
    admin_menu_kb, admin_products_kb, admin_product_list_kb,
    admin_product_detail_kb, category_select_kb, admin_categories_kb, skip_kb
)
from states import AddProductStates, AddCategoryStates
from locales.uz import TEXTS

router = Router()


class IsAdmin(Filter):
    async def __call__(self, event, is_admin=False) -> bool:
        return is_admin


router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


# ============ PRODUCTS ============

@router.message(F.text == TEXTS["btn_admin_products"])
async def admin_products(message: Message):
    await message.answer(TEXTS["admin_products"], reply_markup=admin_products_kb())


@router.callback_query(F.data == "admin_products")
async def admin_products_callback(callback: CallbackQuery):
    await callback.message.edit_text(TEXTS["admin_products"], reply_markup=admin_products_kb())
    await callback.answer()


@router.callback_query(F.data == "admin_list_products")
async def admin_list_products(callback: CallbackQuery):
    async with AsyncSessionLocal() as session:
        products = await get_all_products(session)

    if not products:
        await callback.message.edit_text("📦 Mahsulotlar yo'q.", reply_markup=admin_products_kb())
        await callback.answer()
        return

    await callback.message.edit_text(
        f"📋 Jami {len(products)} ta mahsulot:",
        reply_markup=admin_product_list_kb(products)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_prod_"))
async def admin_product_detail(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[2])
    async with AsyncSessionLocal() as session:
        p = await get_product(session, product_id)

    if not p:
        await callback.answer("Mahsulot topilmadi", show_alert=True)
        return

    price_info = f"💰 Narx: {p.price:,.0f} so'm"
    if p.discount_price:
        price_info += f"\n🔥 Aksiya: {p.discount_price:,.0f} so'm"

    text = (
        f"📦 <b>{p.name_uz}</b>\n\n"
        f"{price_info}\n"
        f"📊 Miqdor: {p.quantity} dona\n"
        f"⚠️ Min: {p.min_quantity} dona\n"
        f"{'✅ Aktiv' if p.is_active else '❌ Nofaol'}"
    )

    await callback.message.edit_text(text, reply_markup=admin_product_detail_kb(product_id))
    await callback.answer()


# Edit price
@router.callback_query(F.data.startswith("edit_price_"))
async def edit_price_start(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split("_")[2])
    await state.update_data(edit_product_id=product_id, edit_field="price")
    await callback.message.edit_text("💰 Yangi narxni kiriting (so'mda):")
    await state.set_state(AddProductStates.price)
    await callback.answer()


# Edit quantity
@router.callback_query(F.data.startswith("edit_qty_"))
async def edit_qty_start(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split("_")[2])
    await state.update_data(edit_product_id=product_id, edit_field="quantity")
    await callback.message.edit_text("📊 Yangi miqdorni kiriting (dona):")
    await state.set_state(AddProductStates.quantity)
    await callback.answer()


# Edit discount
@router.callback_query(F.data.startswith("edit_discount_"))
async def edit_discount_start(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split("_")[2])
    await state.update_data(edit_product_id=product_id, edit_field="discount_price")
    await callback.message.edit_text("🔥 Aksiya narxini kiriting (0 = aksiya yo'q):")
    await state.set_state(AddProductStates.discount_price)
    await callback.answer()


# Delete product
@router.callback_query(F.data.startswith("delete_prod_"))
async def delete_product_cb(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[2])
    async with AsyncSessionLocal() as session:
        await delete_product(session, product_id)
    await callback.message.edit_text("🗑 Mahsulot o'chirildi.", reply_markup=admin_products_kb())
    await callback.answer("✅ O'chirildi")


# ============ ADD PRODUCT FSM ============

@router.callback_query(F.data == "admin_add_product")
async def start_add_product(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(TEXTS["ask_product_name"])
    await state.set_state(AddProductStates.name_uz)
    await callback.answer()


@router.message(AddProductStates.name_uz)
async def got_product_name(message: Message, state: FSMContext):
    await state.update_data(name_uz=message.text.strip())
    await message.answer(TEXTS["ask_product_name_ru"], reply_markup=skip_kb())
    await state.set_state(AddProductStates.name_ru)


@router.message(AddProductStates.name_ru)
async def got_product_name_ru(message: Message, state: FSMContext):
    text = message.text.strip()
    if text != TEXTS["skip"]:
        await state.update_data(name_ru=text)
    await message.answer(TEXTS["ask_product_price"])
    await state.set_state(AddProductStates.price)


@router.message(AddProductStates.price)
async def got_product_price(message: Message, state: FSMContext):
    data = await state.get_data()
    edit_field = data.get("edit_field")

    try:
        value = float(message.text.strip().replace(",", "").replace(" ", ""))
    except ValueError:
        await message.answer("❌ Noto'g'ri narx. Raqam kiriting:")
        return

    if edit_field == "price":
        # Editing existing product
        product_id = data.get("edit_product_id")
        async with AsyncSessionLocal() as session:
            p = await update_product(session, product_id, price=value)
        await state.clear()
        await message.answer(
            f"✅ Narx yangilandi: {value:,.0f} so'm",
            reply_markup=admin_menu_kb()
        )
        return

    await state.update_data(price=value)
    await message.answer(TEXTS["ask_product_qty"])
    await state.set_state(AddProductStates.quantity)


@router.message(AddProductStates.quantity)
async def got_product_qty(message: Message, state: FSMContext):
    data = await state.get_data()
    edit_field = data.get("edit_field")

    try:
        value = int(message.text.strip())
    except ValueError:
        await message.answer("❌ Noto'g'ri miqdor. Raqam kiriting:")
        return

    if edit_field == "quantity":
        product_id = data.get("edit_product_id")
        async with AsyncSessionLocal() as session:
            await update_product(session, product_id, quantity=value)
        await state.clear()
        await message.answer(
            f"✅ Miqdor yangilandi: {value} dona",
            reply_markup=admin_menu_kb()
        )
        return

    await state.update_data(quantity=value)
    await message.answer(TEXTS["ask_product_minqty"])
    await state.set_state(AddProductStates.min_quantity)


@router.message(AddProductStates.min_quantity)
async def got_min_qty(message: Message, state: FSMContext):
    try:
        value = int(message.text.strip())
    except ValueError:
        await message.answer("❌ Raqam kiriting:")
        return
    await state.update_data(min_quantity=value)
    await message.answer(TEXTS["ask_product_discount"], reply_markup=skip_kb())
    await state.set_state(AddProductStates.discount_price)


@router.message(AddProductStates.discount_price)
async def got_discount(message: Message, state: FSMContext):
    data = await state.get_data()
    edit_field = data.get("edit_field")
    text = message.text.strip()

    discount = None
    if text not in (TEXTS["skip"], "0"):
        try:
            discount = float(text.replace(",", "").replace(" ", ""))
        except ValueError:
            await message.answer("❌ Raqam kiriting:")
            return

    if edit_field == "discount_price":
        product_id = data.get("edit_product_id")
        async with AsyncSessionLocal() as session:
            await update_product(session, product_id, discount_price=discount)
        await state.clear()
        await message.answer(
            f"✅ Aksiya narxi yangilandi!",
            reply_markup=admin_menu_kb()
        )
        return

    await state.update_data(discount_price=discount)

    # Choose category
    async with AsyncSessionLocal() as session:
        categories = await get_categories(session)

    if not categories:
        await message.answer(
            "❌ Avval kategoriya qo'shing!\n\n"
            f"Buning uchun: {TEXTS['btn_admin_categories']} → Kategoriya qo'shing",
            reply_markup=admin_menu_kb()
        )
        await state.clear()
        return

    await message.answer(TEXTS["ask_product_category"], reply_markup=category_select_kb(categories))
    await state.set_state(AddProductStates.category)


@router.callback_query(AddProductStates.category, F.data.startswith("select_cat_"))
async def got_category(callback: CallbackQuery, state: FSMContext):
    cat_id = int(callback.data.split("_")[2])
    await state.update_data(category_id=cat_id)
    await callback.message.edit_text(TEXTS["ask_product_desc"])
    await state.set_state(AddProductStates.description)
    await callback.answer()


@router.message(AddProductStates.description)
async def got_description(message: Message, state: FSMContext):
    text = message.text.strip()
    if text != TEXTS["skip"]:
        await state.update_data(description=text)
    await message.answer(TEXTS["ask_product_image"], reply_markup=skip_kb())
    await state.set_state(AddProductStates.image)


@router.message(AddProductStates.image, F.photo)
async def got_image_photo(message: Message, state: FSMContext):
    # Get the best quality photo
    photo = message.photo[-1]
    await state.update_data(image_url=photo.file_id)
    await finish_add_product(message, state)


@router.message(AddProductStates.image, F.text)
async def got_image_skip(message: Message, state: FSMContext):
    # Skipped or URL
    text = message.text.strip()
    if text not in (TEXTS["skip"],) and text.startswith("http"):
        await state.update_data(image_url=text)
    await finish_add_product(message, state)


async def finish_add_product(message: Message, state: FSMContext):
    data = await state.get_data()
    await state.clear()

    async with AsyncSessionLocal() as session:
        product = await create_product(
            session,
            name_uz=data.get("name_uz", ""),
            name_ru=data.get("name_ru"),
            price=data.get("price", 0),
            quantity=data.get("quantity", 0),
            min_quantity=data.get("min_quantity", 5),
            discount_price=data.get("discount_price"),
            category_id=data.get("category_id"),
            description=data.get("description"),
            image_url=data.get("image_url"),
        )

    await message.answer(
        TEXTS["product_added"].format(
            name=product.name_uz,
            price=product.price,
            qty=product.quantity
        ),
        reply_markup=admin_menu_kb()
    )


# ============ CATEGORIES ============

@router.message(F.text == TEXTS["btn_admin_categories"])
async def admin_categories(message: Message):
    async with AsyncSessionLocal() as session:
        categories = await get_categories(session)
    await message.answer(
        "📂 <b>Kategoriyalar:</b>",
        reply_markup=admin_categories_kb(categories)
    )


@router.callback_query(F.data == "admin_add_category")
async def start_add_category(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(TEXTS["ask_category_name"])
    await state.set_state(AddCategoryStates.name)
    await callback.answer()


@router.message(AddCategoryStates.name)
async def got_category_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await message.answer(TEXTS["ask_category_emoji"], reply_markup=skip_kb())
    await state.set_state(AddCategoryStates.emoji)


@router.message(AddCategoryStates.emoji)
async def got_category_emoji(message: Message, state: FSMContext):
    data = await state.get_data()
    text = message.text.strip()
    emoji = text if text != TEXTS["skip"] else "📦"
    name = data.get("name", "")

    async with AsyncSessionLocal() as session:
        cat = await create_category(session, name_uz=name, emoji=emoji)

    await state.clear()
    await message.answer(
        TEXTS["category_added"].format(emoji=emoji, name=name),
        reply_markup=admin_menu_kb()
    )


# ============ LOW STOCK ============

@router.message(F.text == TEXTS["btn_admin_low_stock"])
async def low_stock(message: Message):
    async with AsyncSessionLocal() as session:
        products = await get_low_stock_products(session)

    if not products:
        await message.answer(TEXTS["no_low_stock"])
        return

    text = TEXTS["low_stock_header"]
    for p in products:
        text += TEXTS["low_stock_item"].format(name=p.name_uz, qty=p.quantity)

    await message.answer(text)
