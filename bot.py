import telebot
import sqlite3
import time
from telebot import types

# আপনার তথ্য
API_TOKEN = '8795865258:AAGE8vIywX8ZnCLZv_1GDBuwFVZD5Nh7IYY'
bot = telebot.TeleBot(API_TOKEN)
ADMIN_ID = '7502317010' 
CHANNEL_ID = '@modifyforjoshim'

print("--- বট সেটআপ শুরু হচ্ছে ---")

# ডাটাবেস চেক
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                      (user_id TEXT PRIMARY KEY, coins INTEGER, is_blocked INTEGER DEFAULT 0)''')
    conn.commit()
    conn.close()
    print("✅ ডাটাবেস কানেক্টেড!")

def get_user_data(user_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT coins, is_blocked FROM users WHERE user_id = ?", (str(user_id),))
    result = cursor.fetchone()
    conn.close()
    return result if result else (0, 0)

def update_coins(user_id, amount):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    coins, blocked = get_user_data(user_id)
    cursor.execute("INSERT OR REPLACE INTO users (user_id, coins, is_blocked) VALUES (?, ?, ?)", 
                   (str(user_id), coins + amount, blocked))
    conn.commit()
    conn.close()

def check_join(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ['member', 'administrator', 'creator']
    except: return False

# মেনু ডিজাইন
def main_menu():
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    markup.add('💰 ব্যালেন্স', '🔗 রেফার লিঙ্ক', '📢 মেম্বার অর্ডার', '💳 কয়েন কিনুন')
    return markup

def join_menu():
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("📢 চ্যানেলে জয়েন করুন", url="https://t.me/modifyforjoshim")
    btn2 = types.InlineKeyboardButton("✅ জয়েন করেছি", callback_data="check_done")
    markup.add(btn, btn2)
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    print(f"👤 নতুন ইউজার স্টার্ট দিয়েছে: {message.chat.id}")
    coins, blocked = get_user_data(message.chat.id)
    if blocked:
        bot.reply_to(message, "🚫 দুঃখিত! আপনাকে বট থেকে ব্লক করা হয়েছে।")
        return
    if not check_join(message.chat.id):
        bot.send_message(message.chat.id, "স্বাগতম! বট ব্যবহার করতে আমাদের চ্যানেলে জয়েন করুন।", reply_markup=join_menu())
        return
    update_coins(message.chat.id, 0)
    bot.send_message(message.chat.id, "স্বাগতম জসিম ভাই! নিচের অপশনগুলো ব্যবহার করুন:", reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: call.data == "check_done")
def check_callback(call):
    if check_join(call.message.chat.id):
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.send_message(call.message.chat.id, "ধন্যবাদ! এখন বট ব্যবহার করতে পারবেন।", reply_markup=main_menu())
    else:
        bot.answer_callback_query(call.id, "আপনি এখনো জয়েন করেননি!", show_alert=True)

# এডমিন কমান্ড
@bot.message_handler(commands=['add'])
def add_coins(message):
    if str(message.chat.id) == ADMIN_ID:
        try:
            args = message.text.split()
            target_id, amount = args[1], int(args[2])
            update_coins(target_id, amount)
            bot.reply_to(message, f"✅ ইউজার {target_id}-কে {amount} কয়েন দেওয়া হয়েছে।")
            bot.send_message(target_id, f"🎁 এডমিন আপনাকে {amount} কয়েন দিয়েছে।")
            print(f"💰 কয়েন অ্যাড করা হয়েছে: {target_id} -> {amount}")
        except: bot.reply_to(message, "ভুল! `/add আইডি কয়েন` লিখুন।")

@bot.message_handler(func=lambda message: True)
def handle_msg(message):
    coins, blocked = get_user_data(message.chat.id)
    if blocked: return
    if not check_join(message.chat.id):
        bot.send_message(message.chat.id, "আগে জয়েন করুন!", reply_markup=join_menu())
        return

    if message.text == '💰 ব্যালেন্স':
        bot.reply_to(message, f"আপনার ব্যালেন্স: {coins} কয়েন।")
    elif message.text == '🔗 রেফার লিঙ্ক':
        bot_user = bot.get_me().username
        bot.reply_to(message, f"রেফার লিঙ্ক: https://t.me/{bot_user}?start={message.chat.id}")
    elif message.text == '💳 কয়েন কিনুন':
        pay_text = "💳 বিকাশ (Personal): `01317404705`\nটাকা পাঠিয়ে TrxID এবং পরিমাণ এখানে লিখুন।"
        bot.reply_to(message, pay_text, parse_mode='Markdown')
        bot.register_next_step_handler(message, lambda msg: bot.send_message(ADMIN_ID, f"💳 পেমেন্ট রিকোয়েস্ট!\n🆔 আইডি: `{msg.chat.id}`\n📝 তথ্য: {msg.text}"))
    elif message.text == '📢 মেম্বার অর্ডার':
        if coins < 100:
            bot.reply_to(message, "কমপক্ষে ১০০ কয়েন লাগবে।")
        else:
            msg = bot.reply_to(message, "চ্যানেল লিঙ্ক দিন।")
            bot.register_next_step_handler(msg, lambda m: bot.send_message(ADMIN_ID, f"📢 নতুন অর্ডার!\n🆔 আইডি: `{m.chat.id}`\n🔗 লিঙ্ক: {m.text}"))

init_db()
print("🚀 জসিম ভাইয়ের বট এখন পুরোপুরি লাইভ!")
print("--- মেসেজ আসা শুরু হলে এখানে আইডি দেখা যাবে ---")

while True:
    try:
        bot.polling(none_stop=True)
    except Exception as e:
        print(f"❌ এরর হয়েছে: {e}")
        time.sleep(5)
