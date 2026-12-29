import os, time, threading, telebot
from telebot.types import BotCommand, ReplyKeyboardMarkup, KeyboardButton
from flask import Flask
import phong_crypto

BOT_TOKEN = os.environ.get("CRYPTO_BOT_TOKEN", "").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0").strip() or "0")
app = Flask(__name__)

def kb():
    m = ReplyKeyboardMarkup(resize_keyboard=True)
    m.row(KeyboardButton("📊 Báo cáo"), KeyboardButton("📜 Lịch sử"))
    m.row(KeyboardButton("🔄 Reset ví"), KeyboardButton("🌐 Web Admin"))
    return m

@app.route("/")
def home():
    return "BOT CRYPTO MATRIX V3 + MENU DANG CHAY 24/7!"

if BOT_TOKEN:
    bot = telebot.TeleBot(BOT_TOKEN)
    try:
        bot.remove_webhook()
        bot.set_my_commands([BotCommand("baocao", "Xem báo cáo"), BotCommand("lichsu", "Lịch sử lệnh"), BotCommand("reset", "Reset ví 4 USDT")])
    except Exception:
        pass

    @bot.message_handler(func=lambda m: m.text in ["/start", "/baocao", "/vitien", "📊 Báo cáo"])
    def bc(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, "⏳ Đang quét OKX...", reply_markup=kb())
            bot.send_message(m.chat.id, phong_crypto.xem_bao_cao_nhanh(), reply_markup=kb())

    @bot.message_handler(func=lambda m: m.text in ["/lichsu", "📜 Lịch sử"])
    def ls(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, phong_crypto.xem_lich_su(), reply_markup=kb())

    @bot.message_handler(func=lambda m: m.text in ["/reset", "🔄 Reset ví"])
    def rs(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, phong_crypto.reset_vi_ao(), reply_markup=kb())

    @bot.message_handler(func=lambda m: m.text == "🌐 Web Admin")
    def wb(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, "🌐 Web AI Admin: https://onrender.com\n🌐 Crypto Server: https://onrender.com", reply_markup=kb())

    def loop():
        while True:
            try:
                if ADMIN_ID != 0:
                    tb = phong_crypto.chay_chu_ky_giao_dich()
                    if tb:
                        bot.send_message(ADMIN_ID, tb, reply_markup=kb())
            except Exception:
                pass
            time.sleep(120)

    threading.Thread(target=loop, daemon=True).start()
    threading.Thread(target=lambda: bot.infinity_polling(skip_pending=True), daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
