import telebot
from telebot import types
from io import BytesIO
import re
import threading
import time

API_TOKEN = '6900147488:AAEuaTExpQhtuyT7XuenFV5ePIrSe_gflaM'
bot = telebot.TeleBot(API_TOKEN)

# Dictionary to store user data and timers
# Structure: {chat_id: {'text': "all text...", 'timer': TimerObject}}
user_data = {}

def get_reset_markup():
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("🔄 RESTART BOT", callback_data="reset_bot")
    markup.add(btn)
    return markup

@bot.message_handler(commands=['start', 'help'])
def handle_start(message):
    welcome = (
        "<b>🎉 BUBALULA BOT IS ACTIVE 🤖✨</b>\n\n"
        "<b>💥 Created By @Lohit_69💎</b>\n\n"
        "<b>📥 SEND YOUR LIST BELOW:</b>\n"
        "Paste your list (even in multiple messages). I will wait a moment and send ONE file."
    )
    bot.send_message(message.chat.id, welcome, parse_mode="HTML", reply_markup=get_reset_markup())

def finalize_processing(chat_id):
    """This function runs once the timer expires"""
    data = user_data.get(chat_id)
    if not data or not data['text']:
        return

    full_text = data['text']
    lines = full_text.split('\n')
    extracted = []

    for line in lines:
        if "✅" in line:
            nums = re.findall(r'\d+', line)
            if nums:
                phone_num = max(nums, key=len)
                extracted.append(phone_num)

    if extracted:
        output = "\n".join(extracted)
        bio = BytesIO(output.encode('utf-8'))
        bio.name = "combined_results.txt"

        bot.send_document(
            chat_id, 
            bio, 
            caption=f"<b>✅ COMPLETED!\nTotal Extracted: {len(extracted)} numbers.</b>",
            parse_mode="HTML",
            reply_markup=get_reset_markup()
        )
    else:
        bot.send_message(chat_id, "<b>❌ ERROR: No lines with ✅ found.</b>", parse_mode="HTML")
    
    # Clear memory for this user
    if chat_id in user_data:
        del user_data[chat_id]

@bot.message_handler(func=lambda message: True)
def collect_messages(message):
    if message.text.startswith('/'):
        return

    chat_id = message.chat.id

    # Initialize user buffer if not exists
    if chat_id not in user_data:
        user_data[chat_id] = {'text': "", 'timer': None}

    # Append new text to the buffer
    user_data[chat_id]['text'] += "\n" + message.text

    # Reset/Start the timer (waits 2 seconds for more messages)
    if user_data[chat_id]['timer'] is not None:
        user_data[chat_id]['timer'].cancel()

    # Create a new timer
    t = threading.Timer(2.0, finalize_processing, args=[chat_id])
    user_data[chat_id]['timer'] = t
    t.start()

@bot.callback_query_handler(func=lambda call: call.data == "reset_bot")
def reset_callback(call):
    bot.answer_callback_query(call.id, "Bot Cleared ✅")
    if call.message.chat.id in user_data:
        del user_data[call.message.chat.id]
    bot.send_message(call.message.chat.id, "<b>🔄 READY! Send me a new list.</b>", parse_mode="HTML")

print("--- BOT IS RUNNING ---")
bot.infinity_polling()
