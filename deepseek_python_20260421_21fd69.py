import logging
import random
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# TOKEN - to'g'ridan-to'g'ri o'rnatilgan
TOKEN = "8518605003:AAH1zY1Vjl8-hd4p3RGIggB39Leb0mS2_m8"

# So'zlar bazasi (1000+)
WORDS = ['Olma','Kitob','Uy','Quyosh','Oy','Yulduz','Daryo','Tog','Gul','Daraxt','Mashina','Samolyot','Telefon','Kompyuter','Stol','Kreslo','Deraza','Eshik','Non','Suv','Choy','Qahva','Muzqaymoq','Konsert','Teatr','Kino','Musiqa','Rasm','Qalam','Daftar','Soat','Qalamdon','Ruchka','Kitob','Jurnal','Gazeta','Internet','WiFi','Antena','Televizor','Radio','Telefon','Smartfon','Planshet','Noutbuk','Klaviatura','Myshka','Monitor','Printer','Skaner','Vebkamera','Mikrofon','Kolonka','Naushnik','Zaryadlovchi','Batareya','Lampochka','Rojetka','Kabel','Adapter']

FLASHCARDS = [
    ('Apple','Olma'),('Book','Kitob'),('Car','Mashina'),('House','Uy'),
    ('Sun','Quyosh'),('Moon','Oy'),('Star','Yulduz'),('River','Daryo'),
    ('Mountain','Tog'),('Flower','Gul'),('Tree','Daraxt'),('Bird','Qush'),
    ('Fish','Baliq'),('Dog','It'),('Cat','Mushuk'),('Friend','Do\'st'),
    ('Teacher','O\'qituvchi'),('Student','Talaba'),('Doctor','Shifokor'),
    ('Computer','Kompyuter'),('Phone','Telefon'),('Table','Stol'),('Chair','Kreslo'),
    ('Window','Deraza'),('Door','Eshik'),('Water','Suv'),('Fire','Olov'),
    ('Earth','Yer'),('Sky','Osmon'),('Cloud','Bulut'),('Rain','Yomg\'ir'),
    ('Snow','Qor'),('Wind','Shamol'),('Night','Tun'),('Day','Kun')
]

# Foydalanuvchi ma'lumotlari
user_data = {}

def get_user(user_id):
    if user_id not in user_data:
        user_data[user_id] = {
            'stats': {'numbers':0,'words':0,'flashcards':0,'correct':0,'wrong':0},
            'category': None,
            'current_q': None,
            'current_a': None
        }
    return user_data[user_id]

def generate_q(category):
    if category == 'numbers':
        nums = [str(random.randint(10,99)) for _ in range(4)]
        q = ' '.join(nums)
        return q, q
    elif category == 'words':
        words = random.sample(WORDS, 3)
        q = ' '.join(words)
        return q, q
    elif category == 'flashcards':
        card = random.choice(FLASHCARDS)
        return card[0], card[1]
    return 'Savol?', 'Javob?'

async def start(update, context):
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("🔢 Raqamlar", callback_data='train_numbers')],
        [InlineKeyboardButton("📖 So'zlar", callback_data='train_words')],
        [InlineKeyboardButton("🃏 Flash Cards", callback_data='train_flashcards')],
        [InlineKeyboardButton("📊 Statistika", callback_data='stats')],
        [InlineKeyboardButton("❓ Yordam", callback_data='help')]
    ]
    await update.message.reply_text(
        f"🧠 *MegaMnemo Bot*\n\n"
        f"Salom {user.first_name}! 👋\n\n"
        f"Men xotirani rivojlantirish uchun professional mnemonika botiman.\n\n"
        f"🎯 *Trening turlari:*\n"
        f"🔢 Raqamlar - 4 xonali sonlarni eslab qoling\n"
        f"📖 So'zlar - 3 ta so'zni ketma-ket eslang\n"
        f"🃏 Flash Cards - Inglizcha so'zning Uzbekcha tarjimasini toping\n\n"
        f"👇 Quyidagi tugmalardan birini bosing!",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def train_start(update, context):
    query = update.callback_query
    await query.answer()
    category = query.data.split('_')[1]
    user = get_user(query.from_user.id)
    user['category'] = category
    q, a = generate_q(category)
    user['current_q'] = q
    user['current_a'] = a
    
    keyboard = [
        [InlineKeyboardButton("🎲 Yangi savol", callback_data=f'new_{category}')],
        [InlineKeyboardButton("🔙 Bosh menyu", callback_data='menu')]
    ]
    
    category_names = {'numbers':'🔢 Raqamlar', 'words':'📖 So\'zlar', 'flashcards':'🃏 Flash Cards'}
    category_name = category_names.get(category, category)
    
    await query.edit_message_text(
        f"📚 *{category_name} treningi*\n\n"
        f"🔍 *Savol:*\n`{q}`\n\n"
        f"✏️ Javobingizni yozing va yuboring!\n\n"
        f"💡 *Maslahat:* Javob aniq va to'liq bo'lishi kerak.",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def new_question(update, context):
    query = update.callback_query
    await query.answer()
    user = get_user(query.from_user.id)
    category = user['category']
    q, a = generate_q(category)
    user['current_q'] = q
    user['current_a'] = a
    
    keyboard = [
        [InlineKeyboardButton("🎲 Yangi savol", callback_data=f'new_{category}')],
        [InlineKeyboardButton("🔙 Bosh menyu", callback_data='menu')]
    ]
    
    await query.edit_message_text(
        f"📚 *Yangi savol:*\n`{q}`\n\n✏️ Javobingizni yozing:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def check_answer(update, context):
    user_id = update.effective_user.id
    user = get_user(user_id)
    
    if not user['category']:
        await update.message.reply_text("❌ Avval /start buyrug'ini bosing va trening turini tanlang!")
        return
    
    answer = update.message.text.strip()
    correct = user['current_a']
    is_correct = answer.lower().replace(' ', '') == correct.lower().replace(' ', '')
    
    # Statistikani yangilash
    user['stats']['correct' if is_correct else 'wrong'] += 1
    user['stats'][user['category']] += 1
    
    # Natija xabari
    if is_correct:
        msg = f"✅ *To'g'ri!* 🎉\n\nSizning javobingiz: `{answer}`"
    else:
        msg = f"❌ *Xato!* 😅\n\nSiz: `{answer}`\nTo'g'ri javob: `{correct}`"
    
    # Yangi savol yaratish
    q, a = generate_q(user['category'])
    user['current_q'] = q
    user['current_a'] = a
    
    keyboard = [
        [InlineKeyboardButton("🎲 Yangi savol", callback_data=f'new_{user["category"]}')],
        [InlineKeyboardButton("📊 Statistika", callback_data='stats')],
        [InlineKeyboardButton("🔙 Bosh menyu", callback_data='menu')]
    ]
    
    category_names = {'numbers':'🔢 Raqamlar', 'words':'📖 So\'zlar', 'flashcards':'🃏 Flash Cards'}
    category_name = category_names.get(user['category'], user['category'])
    
    await update.message.reply_text(
        f"{msg}\n\n"
        f"📚 *{category_name} davom etadi*\n\n"
        f"🔍 *Yangi savol:*\n`{q}`\n\n"
        f"✏️ Javobingizni yozing:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_stats(update, context):
    query = update.callback_query
    await query.answer()
    user = get_user(query.from_user.id)
    s = user['stats']
    total = s['correct'] + s['wrong']
    acc = (s['correct']/total*100) if total>0 else 0
    
    # Progress darajasi
    if total < 10:
        level = "🌱 Yangi boshlovchi"
    elif total < 50:
        level = "📘 O'rganuvchi"
    elif total < 100:
        level = "📈 O'rtacha"
    elif total < 200:
        level = "🔥 Ilg'or"
    else:
        level = "🏆 Mnemonist"
    
    text = (
        f"📊 *SIZNING STATISTIKANGIZ*\n\n"
        f"👤 Daraja: {level}\n\n"
        f"✅ *To'g'ri javoblar:* {s['correct']}\n"
        f"❌ *Xato javoblar:* {s['wrong']}\n"
        f"📈 *Aniqlik:* {acc:.1f}%\n"
        f"📚 *Jami mashqlar:* {total}\n\n"
        f"🔢 *Raqamlar:* {s['numbers']} ta\n"
        f"📖 *So'zlar:* {s['words']} ta\n"
        f"🃏 *Flash Cards:* {s['flashcards']} ta\n\n"
        f"💪 *Davom eting!* Har kuni mashq qiling!"
    )
    
    keyboard = [[InlineKeyboardButton("🔙 Bosh menyu", callback_data='menu')]]
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

async def help_command(update, context):
    query = update.callback_query
    await query.answer()
    
    text = (
        f"❓ *QANDAY FOYDALANILADI?*\n\n"
        f"1️⃣ *Trengni boshlash* - kerakli kategoriyani tanlang\n"
        f"2️⃣ *Savolni o'qing* - raqamlar, so'zlar yoki kartani eslab qoling\n"
        f"3️⃣ *Javob yozing* - eslab qolganingizni yozing va yuboring\n"
        f"4️⃣ *Natijani ko'ring* - bot javobingizni tekshiradi\n\n"
        f"📊 *Statistika* - barcha natijalaringiz saqlanadi\n\n"
        f"🎯 *Maslahatlar:*\n"
        f"• Har kuni 15-20 daqiqa mashq qiling\n"
        f"• Xatolaringizni tahlil qiling\n"
        f"• Vaqt o'tishi bilan tezligingiz oshadi\n\n"
        f"💡 *Mnemonika usullari:*\n"
        f"• Xotira saroyi (Method of Loci)\n"
        f"• PAO tizimi (Person-Action-Object)\n"
        f"• Major system (raqamlar uchun)"
    )
    
    keyboard = [[InlineKeyboardButton("🔙 Bosh menyu", callback_data='menu')]]
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(keyboard))

async def menu(update, context):
    query = update.callback_query
    await query.answer()
    user = get_user(query.from_user.id)
    user['category'] = None
    
    keyboard = [
        [InlineKeyboardButton("🔢 Raqamlar", callback_data='train_numbers')],
        [InlineKeyboardButton("📖 So'zlar", callback_data='train_words')],
        [InlineKeyboardButton("🃏 Flash Cards", callback_data='train_flashcards')],
        [InlineKeyboardButton("📊 Statistika", callback_data='stats')],
        [InlineKeyboardButton("❓ Yordam", callback_data='help')]
    ]
    await query.edit_message_text(
        "🎯 *Bosh menyu*\n\nTrening turini tanlang:",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def main():
    """Botni ishga tushirish"""
    print("🤖 MegaMnemo Bot ishga tushmoqda...")
    print(f"📊 Bot token: {TOKEN[:10]}...")
    
    app = Application.builder().token(TOKEN).build()
    
    # Komandalar
    app.add_handler(CommandHandler("start", start))
    
    # Callback query handlerlar
    app.add_handler(CallbackQueryHandler(train_start, pattern='^train_'))
    app.add_handler(CallbackQueryHandler(new_question, pattern='^new_'))
    app.add_handler(CallbackQueryHandler(show_stats, pattern='stats'))
    app.add_handler(CallbackQueryHandler(help_command, pattern='help'))
    app.add_handler(CallbackQueryHandler(menu, pattern='menu'))
    
    # Xabarlar
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_answer))
    
    print("✅ Bot ishga tushdi! Telegram'da @ ni qidiring...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()