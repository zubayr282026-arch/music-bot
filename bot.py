import os
import threading
from flask import Flask
import telebot
import yt_dlp

TOKEN = "9147601295:AAHhrn8aPDKrQopZbnVf4X6v_hvW9t7jSlA"
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot ishlamoqda!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Salom! Qo'shiq nomini yozing yoki TikTok / YouTube havolasini yuboring!"
    )

@bot.message_handler(func=lambda message: True)
def download_music(message):
    query = message.text.strip()
    status_msg = bot.send_message(message.chat.id, "Qidirilmoqda va yuklanmoqda, biroz kuting...")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'song_%(id)s.%(ext)s',
        'noplaylist': True,
        'default_search': 'ytsearch1',
        'max_filesize': 45 * 1024 * 1024,
        'quiet': True,
        'no_warnings': True,
    }

    filename = None
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(query, download=True)
            if 'entries' in info:
                if not info['entries']:
                    bot.edit_message_text("Hech narsa topilmadi.", message.chat.id, status_msg.message_id)
                    return
                info = info['entries'][0]

            filename = ydl.prepare_filename(info)
            title = info.get('title', 'Musiqa')
            performer = info.get('uploader', 'SmartMusic')

        mp3_filename = os.path.splitext(filename)[0] + ".mp3"
        os.rename(filename, mp3_filename)
        filename = mp3_filename

        bot.edit_message_text("Telegramga yuborilmoqda...", message.chat.id, status_msg.message_id)

        with open(filename, 'rb') as audio:
            bot.send_audio(message.chat.id, audio, title=title, performer=performer)
        bot.delete_message(message.chat.id, status_msg.message_id)

    except Exception:
        bot.edit_message_text("Xatolik yuz berdi. Boshqa havola yoki qo'shiq nomini yozing.", message.chat.id, status_msg.message_id)
    finally:
        if filename and os.path.exists(filename):
            os.remove(filename)

if __name__ == "__main__":
    threading.Thread(target=run_web).start()
    bot.infinity_polling()
