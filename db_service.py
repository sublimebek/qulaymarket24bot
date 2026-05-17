import random
import string
from datetime import datetime, date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from database.models import User, Category, Product, CartItem, Order, OrderItem


# ============ USER SERVICES ============

async def get_user(session: AsyncSession, telegram_id: int) -> User | None:
    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    return result.scalar_one_or_none()


async def create_user(session: AsyncSession, telegram_id: int, full_name: str, phone: str, is_admin: bool = False) -> User:
    user = User(telegram_id=telegram_id, full_name=full_name, phone=phone, is_admin=is_admin)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def get_all_users(session: AsyncSession) -> list[User]:
    result = await session.execute(select(User))
    return result.scalars().all()


# ============ CATEGORY SERVICES ============

async def get_categories(session: AsyncSession) -> list[Category]:
    result = await session.execute(
        select(Category).where(Category.is_active == True)
    )
    return result.scalars().all()


async def create_category(session: AsyncSession, name_uz: str, emoji: str = "📦") -> Category:
    cat = Category(name_uz=name_uz, emoji=emoji)
    session.add(cat)
    await session.commit()
    await session.refresh(cat)
    return cat


async def get_category(session: AsyncSession, cat_id: int) -> Category | None:
    result = await session.execute(select(Category).where(Category.id == cat_id))
    return result.scalar_one_or_none()


# ============ PRODUCT SERVICES ============

async def get_products_by_category(session: AsyncSession, category_id: int) -> list[Product]:
    result = await session.execute(
        select(Product).where(
            and_(Product.category_id == category_id, Product.is_active == True)
        )
    )
    return result.scalars().all()


async def get_product(session: AsyncSession, product_id: int) -> Product | None:
    result = await session.execute(select(Product).where(Product.id == product_id))
    return result.scalar_one_or_none()


async def search_products(session: AsyncSession, query: str) -> list[Product]:
    q = f"%{query.lower()}%"
    result = await session.execute(
        select(Product).where(
            and_(
                Product.is_active == True,
                or_(
                    func.lower(Product.name_uz).like(q),
                    func.lower(Product.name_ru).like(q),
                )
            )
        ).limit(15)
    )
    return result.scalars().all()


async def get_discount_products(session: AsyncSession) -> list[Product]:
    result = await session.execute(
        select(Product).where(
            and_(
                Product.is_active == True,
                Product.discount_price != None,
                Product.discount_price > 0
            )
        )
    )
    return result.scalars().all()


async def get_all_products(session: AsyncSession) -> list[Product]:
    result = await session.execute(select(Product).where(Product.is_active == True))
    return result.scalars().all()


async def create_product(session: AsyncSession, **kwargs) -> Product:
    p = Product(**kwargs)
    session.add(p)
    await session.commit()
    await session.refresh(p)
    return p


async def update_product(session: AsyncSession, product_id: int, **kwargs) -> Product | None:
    p = await get_product(session, product_id)
    if not p:
        return None
    for key, value in kwargs.items():
        setattr(p, key, value)
    await session.commit()
    await session.refresh(p)
    return p


async def delete_product(session: AsyncSession, product_id: int):
    p = await get_product(session, product_id)
    if p:
        p.is_active = False
        await session.commit()


async def get_low_stock_products(session: AsyncSession) -> list[Product]:
    result = await session.execute(
        select(Product).where(
            and_(
                Product.is_active == True,
                Product.quantity <= Product.min_quantity
            )
        )
    )
    return result.scalars().all()


# ============ CART SERVICES ============

async def get_cart(session: AsyncSession, user_id: int) -> list[CartItem]:
    result = await session.execute(
        select(CartItem).where(CartItem.user_id == user_id)
    )
    items = result.scalars().all()
    # Load products
    for item in items:
        await session.refresh(item, ["product"])
    return items


async def add_to_cart(session: AsyncSession, user_id: int, product_id: int) -> bool:
    """Returns True if added, False if already in cart"""
    result = await session.execute(
        select(CartItem).where(
            and_(CartItem.user_id == user_id, CartItem.product_id == product_id)
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        return False
    item = CartItem(user_id=user_id, product_id=product_id, quantity=1)
    session.add(item)
    await session.commit()
    return True


async def update_cart_item(session: AsyncSession, user_id: int, product_id: int, delta: int):
    result = await session.execute(
        select(CartItem).where(
            and_(CartItem.user_id == user_id, CartItem.product_id == product_id)
        )
    )
    item = result.scalar_one_or_none()
    if item:
        item.quantity += delta
        if item.quantity <= 0:
            await session.delete(item)
        await session.commit()


async def clear_cart(session: AsyncSession, user_id: int):
    result = await session.execute(
        select(CartItem).where(CartItem.user_id == user_id)
    )
    items = result.scalars().all()
    for item in items:
        await session.delete(item)
    await session.commit()


# ============ ORDER SERVICES ============

def generate_order_code() -> str:
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


async def create_order(session: AsyncSession, user_id: int, cart_items: list, pickup_time: str) -> Order:
    code = generate_order_code()
    # Ensure unique code
    while True:
        existing = await session.execute(select(Order).where(Order.code == code))
        if not existing.scalar_one_or_none():
            break
        code = generate_order_code()

    total = 0
    for item in cart_items:
        price = item.product.discount_price if item.product.discount_price else item.product.price
        total += price * item.quantity

    # Get user db id
    user_result = await session.execute(select(User).where(User.telegram_id == user_id))
    user = user_result.scalar_one_or_none()

    order = Order(
        user_id=user.id,
        code=code,
        status="pending",
        total_price=total,
        pickup_time=pickup_time,
        payment_type="cash"
    )
    session.add(order)
    await session.flush()

    for item in cart_items:
        price = item.product.discount_price if item.product.discount_price else item.product.price
        oi = OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=price
        )
        session.add(oi)
        # Decrease stock
        product = await get_product(session, item.product_id)
        if product:
            product.quantity = max(0, product.quantity - item.quantity)

    await session.commit()
    await session.refresh(order)
    return order


async def get_order(session: AsyncSession, order_id: int) -> Order | None:
    result = await session.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if order:
        await session.refresh(order, ["items", "user"])
        for item in order.items:
            await session.refresh(item, ["product"])
    return order


async def get_orders_by_user(session: AsyncSession, telegram_id: int) -> list[Order]:
    user_result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    user = user_result.scalar_one_or_none()
    if not user:
        return []
    result = await session.execute(
        select(Order).where(Order.user_id == user.id).order_by(Order.created_at.desc()).limit(10)
    )
    return result.scalars().all()


async def get_active_orders(session: AsyncSession) -> list[Order]:
    result = await session.execute(
        select(Order).where(
            Order.status.in_(["pending", "preparing", "ready"])
        ).order_by(Order.created_at.desc())
    )
    orders = result.scalars().all()
    return orders


async def update_order_status(session: AsyncSession, order_id: int, status: str) -> Order | None:
    order = await get_order(session, order_id)
    if order:
        order.status = status
        order.updated_at = datetime.utcnow()
        await session.commit()
        await session.refresh(order)
    return order


# ============ ANALYTICS ============

async def get_analytics(session: AsyncSession) -> dict:
    today = date.today()
    today_start = datetime(today.year, today.month, today.day)

    # Today orders
    today_result = await session.execute(
        select(func.count(Order.id), func.sum(Order.total_price)).where(
            and_(
                Order.created_at >= today_start,
                Order.status != "cancelled"
            )
        )
    )
    today_data = today_result.one()

    # Month orders
    month_start = datetime(today.year, today.month, 1)
    month_result = await session.execute(
        select(func.count(Order.id), func.sum(Order.total_price)).where(
            and_(
                Order.created_at >= month_start,
                Order.status != "cancelled"
            )
        )
    )
    month_data = month_result.one()

    # Users count
    users_result = await session.execute(select(func.count(User.id)))
    total_users = users_result.scalar()

    # Products count
    products_result = await session.execute(
        select(func.count(Product.id)).where(Product.is_active == True)
    )
    total_products = products_result.scalar()

    return {
        "today_orders": today_data[0] or 0,
        "today_revenue": today_data[1] or 0,
        "month_orders": month_data[0] or 0,
        "month_revenue": month_data[1] or 0,
        "total_users": total_users or 0,
        "total_products": total_products or 0,
    }
