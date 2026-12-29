import os, time, threading, telebot
from flask import Flask
import phong_crypto

BOT_TOKEN = os.environ.get("CRYPTO_BOT_TOKEN", "").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0").strip() or "0")
app = Flask(__name__)

@app.route("/")
def home():
    return "BOT CRYPTO MATRIX V3 DANG CHAY 24/7!"

if not BOT_TOKEN:
    print("LOI: Chua dien CRYPTO_BOT_TOKEN!", flush=True)
else:
    bot = telebot.TeleBot(BOT_TOKEN)
    try:
        me = bot.get_me()
        print(f"DA KET NOI BOT: @{me.username}", flush=True)
        bot.remove_webhook()
    except Exception as e:
        print(f"LOI TELEGRAM: {e}", flush=True)

    @bot.message_handler(commands=["start", "baocao", "vitien"])
    def gui_bao_cao(message):
        if ADMIN_ID != 0 and message.chat.id != ADMIN_ID:
            return
        bot.send_message(message.chat.id, "⏳ Đang phân tích đa chỉ báo từ OKX...")
        try:
            bot.send_message(message.chat.id, phong_crypto.xem_bao_cao_nhanh())
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Lỗi: {e}")

    @bot.message_handler(commands=["lichsu"])
    def gui_lich_su(message):
        if ADMIN_ID == 0 or message.chat.id == ADMIN_ID:
            bot.send_message(message.chat.id, phong_crypto.xem_lich_su())

    @bot.message_handler(commands=["reset"])
    def gui_reset(message):
        if ADMIN_ID == 0 or message.chat.id == ADMIN_ID:
            bot.send_message(message.chat.id, phong_crypto.reset_vi_ao())

    def vong_lap():
        while True:
            try:
                if ADMIN_ID != 0:
                    tb = phong_crypto.chay_chu_ky_giao_dich()
                    if tb:
                        bot.send_message(ADMIN_ID, tb)
            except Exception as e:
                print(f"Loi vong lap: {e}", flush=True)
            time.sleep(120)

    threading.Thread(target=vong_lap, daemon=True).start()
    threading.Thread(target=lambda: bot.infinity_polling(skip_pending=True), daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
