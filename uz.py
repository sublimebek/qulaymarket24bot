# All bot texts in Uzbek (default)

TEXTS = {
    # === START ===
    "welcome": "🛒 <b>SuperMarket Botga xush kelibsiz!</b>\n\nBiz orqali mahsulot buyurtma bering, tayyor bo'lganda sizga xabar beramiz!\n\nIltimos, ro'yxatdan o'ting:",
    "ask_name": "👤 Ismingizni kiriting:",
    "ask_phone": "📱 Telefon raqamingizni yuboring:",
    "share_phone": "📲 Telefon raqamni ulashish",
    "registered": "✅ Ro'yxatdan o'tdingiz! Xush kelibsiz, {name}!",

    # === MAIN MENU ===
    "main_menu": "🏠 <b>Bosh menyu</b>\n\nNima qilmoqchisiz?",
    "btn_catalog": "🛍 Katalog",
    "btn_search": "🔍 Qidirish",
    "btn_cart": "🛒 Savat",
    "btn_my_orders": "📦 Buyurtmalarim",
    "btn_discounts": "🔥 Aksiyalar",
    "btn_settings": "⚙️ Sozlamalar",

    # === CATALOG ===
    "choose_category": "📂 <b>Kategoriya tanlang:</b>",
    "no_categories": "❌ Hozircha kategoriyalar yo'q.",
    "choose_product": "📦 <b>{category}</b> mahsulotlari:",
    "no_products": "❌ Bu kategoriyada mahsulotlar yo'q.",
    "product_card": (
        "📦 <b>{name}</b>\n\n"
        "💰 Narx: <b>{price:,.0f} so'm</b>{discount}\n"
        "📊 Mavjud: <b>{qty} dona</b>\n"
        "{desc}"
    ),
    "out_of_stock": "❌ Mahsulot tugagan",
    "btn_add_cart": "🛒 Savatga qo'shish",
    "btn_back": "◀️ Orqaga",
    "btn_main_menu": "🏠 Bosh menyu",

    # === SEARCH ===
    "search_prompt": "🔍 Mahsulot nomini kiriting:\n\n<i>Masalan: cola, sut, non</i>",
    "search_results": "🔍 <b>'{query}' bo'yicha natijalar:</b>",
    "no_search_results": "❌ <b>'{query}'</b> bo'yicha hech narsa topilmadi.\n\nBoshqa so'z bilan urinib ko'ring.",

    # === CART ===
    "cart_empty": "🛒 Savatingiz bo'm-bo'sh.\n\nKatalogdan mahsulot qo'shing!",
    "cart_header": "🛒 <b>Savatingiz:</b>\n\n",
    "cart_total": "\n💰 <b>Jami: {total:,.0f} so'm</b>",
    "cart_item": "• {name} × {qty} = <b>{sum:,.0f} so'm</b>\n",
    "added_to_cart": "✅ <b>{name}</b> savatga qo'shildi!",
    "already_in_cart": "ℹ️ Mahsulot allaqachon savatingizda. Savatga o'ting va miqdorni o'zgartiring.",
    "btn_checkout": "✅ Buyurtma berish",
    "btn_clear_cart": "🗑 Savatni tozalash",
    "cart_cleared": "🗑 Savat tozalandi.",

    # === ORDER ===
    "choose_pickup": "⏰ <b>Mahsulotni qachon olmoqchisiz?</b>",
    "pickup_30": "⚡ 30 daqiqada",
    "pickup_1h": "🕐 1 soatda",
    "pickup_2h": "🕑 2 soatda",
    "pickup_today": "📅 Bugun kechqurun",
    "pickup_tomorrow": "📆 Ertaga",
    "order_confirm": (
        "📋 <b>Buyurtmani tasdiqlash</b>\n\n"
        "{items}\n"
        "💰 Jami: <b>{total:,.0f} so'm</b>\n"
        "⏰ Olish vaqti: <b>{pickup}</b>\n"
        "💳 To'lov: <b>Naqd pul</b>\n\n"
        "Tasdiqlaysizmi?"
    ),
    "btn_confirm": "✅ Tasdiqlash",
    "btn_cancel": "❌ Bekor qilish",
    "order_placed": (
        "🎉 <b>Buyurtmangiz qabul qilindi!</b>\n\n"
        "🔑 Buyurtma kodi: <code>{code}</code>\n"
        "⏰ Olish vaqti: <b>{pickup}</b>\n\n"
        "Buyurtma tayyor bo'lganda sizga xabar beramiz.\n"
        "Do'konga kelganingizda bu kodni ko'rsating!"
    ),
    "order_cancelled": "❌ Buyurtma bekor qilindi.",

    # === ORDER STATUS ===
    "my_orders_empty": "📦 Hozircha buyurtmalaringiz yo'q.",
    "my_orders_header": "📦 <b>Buyurtmalaringiz:</b>\n\n",
    "order_row": "#{code} | {status} | {total:,.0f} so'm | {date}\n",
    "status_pending": "⏳ Kutilmoqda",
    "status_preparing": "👨‍🍳 Tayyorlanmoqda",
    "status_ready": "✅ Tayyor",
    "status_completed": "🏁 Yakunlandi",
    "status_cancelled": "❌ Bekor qilindi",

    # === NOTIFICATIONS ===
    "order_ready_notif": (
        "🔔 <b>Buyurtmangiz tayyor!</b>\n\n"
        "🔑 Kod: <code>{code}</code>\n"
        "📍 Do'konga kelib, ushbu kodni ko'rsating va mahsulotingizni oling!\n"
        "💰 To'lov: Naqd pul"
    ),

    # === DISCOUNTS ===
    "discounts_header": "🔥 <b>Aksiyali mahsulotlar:</b>\n\n",
    "no_discounts": "😔 Hozircha aksiyalar yo'q.",
    "discount_item": "• {name}: <s>{old:,.0f}</s> → <b>{new:,.0f} so'm</b>\n",

    # === ADMIN ===
    "admin_panel": "⚙️ <b>Admin Panel</b>\n\nXush kelibsiz, {name}!",
    "btn_admin_products": "📦 Mahsulotlar",
    "btn_admin_orders": "📋 Buyurtmalar",
    "btn_admin_analytics": "📊 Statistika",
    "btn_admin_categories": "📂 Kategoriyalar",
    "btn_admin_low_stock": "⚠️ Kam qolgan",
    "btn_admin_broadcast": "📢 Xabar yuborish",

    # === ADMIN PRODUCT ===
    "admin_products": "📦 <b>Mahsulotlar boshqaruvi:</b>",
    "btn_add_product": "➕ Mahsulot qo'shish",
    "btn_list_products": "📋 Ro'yxat",
    "ask_product_name": "📦 Mahsulot nomini kiriting (o'zbek tilida):",
    "ask_product_name_ru": "📦 Mahsulot nomini kiriting (rus tilida, ixtiyoriy):\n\n<i>O'tkazib yuborish uchun - yuboring</i>",
    "ask_product_price": "💰 Narxini kiriting (so'mda):\n\n<i>Masalan: 15000</i>",
    "ask_product_qty": "📊 Miqdorini kiriting (dona):",
    "ask_product_category": "📂 Kategoriya tanlang:",
    "ask_product_discount": "🔥 Aksiya narxini kiriting (ixtiyoriy):\n\n<i>Aksiya yo'q bo'lsa 0 kiriting</i>",
    "ask_product_minqty": "⚠️ Minimum miqdor (ogohlantirish chegarasi):\n\n<i>Masalan: 5</i>",
    "ask_product_desc": "📝 Tavsif kiriting (ixtiyoriy):\n\n<i>O'tkazib yuborish uchun - yuboring</i>",
    "ask_product_image": "🖼 Rasm yuboring (ixtiyoriy):\n\n<i>O'tkazib yuborish uchun - yuboring</i>",
    "product_added": "✅ Mahsulot muvaffaqiyatli qo'shildi!\n\n<b>{name}</b>\n💰 {price:,.0f} so'm\n📊 {qty} dona",
    "skip": "O'tkazib yuborish ➡️",

    # === ADMIN CATEGORY ===
    "ask_category_name": "📂 Kategoriya nomini kiriting:",
    "ask_category_emoji": "😊 Emoji tanlang (ixtiyoriy):\n\n<i>Masalan: 🥤 yoki O'tkazib yuborish</i>",
    "category_added": "✅ Kategoriya qo'shildi: {emoji} {name}",

    # === ADMIN ORDERS ===
    "admin_orders": "📋 <b>Faol buyurtmalar:</b>\n\n",
    "no_active_orders": "✅ Hozircha faol buyurtmalar yo'q.",
    "order_detail": (
        "📋 <b>Buyurtma #{code}</b>\n\n"
        "👤 Mijoz: {name}\n"
        "📱 Tel: {phone}\n"
        "⏰ Olish vaqti: {pickup}\n\n"
        "📦 Mahsulotlar:\n{items}\n"
        "💰 Jami: <b>{total:,.0f} so'm</b>\n"
        "📅 Vaqt: {date}"
    ),
    "btn_preparing": "👨‍🍳 Tayyorlanmoqda",
    "btn_ready": "✅ Tayyor",
    "btn_cancel_order": "❌ Bekor qilish",

    # === ANALYTICS ===
    "analytics": (
        "📊 <b>Statistika</b>\n\n"
        "📅 Bugun:\n"
        "  • Buyurtmalar: <b>{today_orders}</b>\n"
        "  • Daromad: <b>{today_revenue:,.0f} so'm</b>\n\n"
        "📆 Shu oy:\n"
        "  • Buyurtmalar: <b>{month_orders}</b>\n"
        "  • Daromad: <b>{month_revenue:,.0f} so'm</b>\n\n"
        "👥 Jami mijozlar: <b>{total_users}</b>\n"
        "📦 Jami mahsulotlar: <b>{total_products}</b>"
    ),

    # === LOW STOCK ===
    "low_stock_header": "⚠️ <b>Kam qolgan mahsulotlar:</b>\n\n",
    "low_stock_item": "• {name}: <b>{qty} dona</b> qoldi\n",
    "no_low_stock": "✅ Barcha mahsulotlar yetarli!",

    # === BROADCAST ===
    "ask_broadcast": "📢 Barcha foydalanuvchilarga yuborish uchun xabar yozing:",
    "broadcast_sent": "✅ Xabar {count} ta foydalanuvchiga yuborildi.",

    # === NEW ORDER ADMIN NOTIF ===
    "new_order_admin": (
        "🔔 <b>YANGI BUYURTMA!</b>\n\n"
        "🔑 Kod: <code>{code}</code>\n"
        "👤 Mijoz: {name}\n"
        "📱 Tel: {phone}\n"
        "⏰ Olish: {pickup}\n\n"
        "📦 Mahsulotlar:\n{items}\n"
        "💰 Jami: <b>{total:,.0f} so'm</b>"
    ),
}
