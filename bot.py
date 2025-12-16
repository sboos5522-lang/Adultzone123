import telebot
import base64
from flask import Flask
from threading import Thread
import time

# --- CONFIGURATION ---
# Aapka Token aur ID yahan set hai
API_TOKEN = '8035728709:AAFNLs4Zngt782sw53n7sIgwLMBZrUs4XNo'
ADMIN_ID = 5164923696

bot = telebot.TeleBot(API_TOKEN)

# --- WEB SERVER (BOT KO 24/7 CHALANE KE LIYE) ---
app = Flask('')

@app.route('/')
def home():
    return "I am alive! Bot chal raha hai."

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- LINK LOGIC ---
def encode_payload(payload):
    return base64.urlsafe_b64encode(payload.encode()).decode()

def decode_payload(payload):
    try:
        return base64.urlsafe_b64decode(payload.encode()).decode()
    except:
        return None

# --- HANDLERS ---
@bot.message_handler(commands=['start'])
def handle_start(message):
    text = message.text.split()
    
    if len(text) > 1:
        # Jab user link par click karega
        payload = text[1]
        file_id = decode_payload(payload)
        
        if file_id:
            try:
                bot.send_message(message.chat.id, "🚀 File dhund raha hoon...")
                # Video bhejna
                bot.send_video(message.chat.id, file_id, caption="🎥 Ye lijiye aapki Movie!\n\n🤖 Join: @Adultzone123_bot")
            except:
                # Agar video fail ho to document try karein
                try:
                    bot.send_document(message.chat.id, file_id, caption="📂 Ye lijiye aapki File!")
                except:
                    bot.send_message(message.chat.id, "❌ Sorry, ye file shayad delete ho gayi hai.")
        else:
            bot.send_message(message.chat.id, "❌ Link invalid hai.")
    else:
        # Normal Start
        bot.reply_to(message, "Hi! Main Movie Bot hoon. Mujhe use karne ke liye Movie Link par click karein.")

# --- FILE UPLOAD (SIRF ADMIN KE LIYE) ---
@bot.message_handler(content_types=['video', 'document'])
def handle_file(message):
    # Check karega ki kya aap (5164923696) Admin hain?
    if message.from_user.id == ADMIN_ID:
        
        file_id = None
        if message.video:
            file_id = message.video.file_id
        elif message.document:
            file_id = message.document.file_id
            
        if file_id:
            code = encode_payload(file_id)
            bot_username = bot.get_me().username
            link = f"https://t.me/{bot_username}?start={code}"
            
            reply = (
                f"✅ **File Save Ho Gayi!**\n\n"
                f"🔗 **Shareable Link:**\n`{link}`\n\n"
                f"👆 Is link ko click karke copy karein."
            )
            bot.reply_to(message, reply, parse_mode="Markdown")
    else:
        bot.reply_to(message, "Aap Admin nahi hain, aap file upload nahi kar sakte.")

# --- START ---
keep_alive()
bot.infinity_polling()
