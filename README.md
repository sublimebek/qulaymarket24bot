# 🛒 SuperMarket Telegram Bot

Professional supermarket management bot built with Python + aiogram v3.

## ✅ Imkoniyatlar

### Mijozlar uchun:
- 📂 Kategoriyalar bo'yicha mahsulotlar
- 🔍 Mahsulot qidirish
- 🛒 Savat tizimi
- 📦 Buyurtma berish va kuzatish
- 🔥 Aksiya mahsulotlari
- 🔔 Buyurtma tayyor bo'lganda bildirishnoma

### Admin uchun:
- ➕ Mahsulot qo'shish / tahrirlash / o'chirish
- 📂 Kategoriyalar boshqaruvi
- 📋 Buyurtmalarni boshqarish
- 📊 Statistika (bugungi/oylik daromad)
- ⚠️ Kam qolgan mahsulotlar ogohlantirishi
- 📢 Barcha foydalanuvchilarga xabar yuborish

---

## 🚀 RAILWAY DEPLOY (BEPUL, 5 DAQIQA)

### 1-qadam: GitHub ga yuklang
1. https://github.com ga kiring
2. "New repository" bosing
3. Nom bering (masalan: `supermarket-bot`)
4. "Create repository" bosing
5. Barcha fayllarni yuklang (upload files)

### 2-qadam: Railway ga deploy
1. https://railway.app ga kiring
2. GitHub bilan login qiling
3. "New Project" → "Deploy from GitHub repo"
4. O'z repozitoriyangizni tanlang
5. "Variables" bo'limiga o'ting va qo'shing:
   - `BOT_TOKEN` = sizning bot tokeningiz
   - `ADMIN_IDS` = sizning Telegram ID raqamingiz
   - `DATABASE_URL` = `sqlite+aiosqlite:///supermarket.db`
6. "Deploy" ni bosing

Bot 2-3 daqiqada ishlaydi! ✅

---

## ⚙️ Sozlamalar (.env)

```
BOT_TOKEN=sizning_token
ADMIN_IDS=sizning_telegram_id
DATABASE_URL=sqlite+aiosqlite:///supermarket.db
```

---

## 📱 Bot buyruqlari

- `/start` — Botni boshlash

---

## 👑 Admin panel

Admin sifatida `/start` yozing — Admin paneli avtomatik ko'rinadi.

### Admin qilish uchun:
`.env` faylida `ADMIN_IDS` ga Telegram ID qo'shing.

---

## 📁 Loyiha tuzilmasi

```
supermarket_bot/
├── bot.py              # Asosiy fayl
├── config.py           # Sozlamalar
├── requirements.txt    # Kutubxonalar
├── railway.toml        # Railway config
├── Procfile            # Deploy config
├── .env                # Maxfiy sozlamalar
├── database/
│   ├── models.py       # DB modellari
│   └── engine.py       # DB ulanish
├── handlers/
│   ├── start.py        # Start va ro'yxat
│   ├── customer.py     # Katalog, qidiruv
│   ├── cart.py         # Savat
│   ├── order.py        # Buyurtma
│   ├── admin.py        # Admin panel
│   ├── product_admin.py # Mahsulot boshqaruvi
│   ├── analytics.py    # Statistika
│   └── staff.py        # Xodimlar, broadcast
├── keyboards/          # Klaviaturalar
├── middlewares/        # Auth, throttle
├── services/           # DB xizmatlari
├── states/             # FSM holatlari
└── locales/            # Matnlar
```
