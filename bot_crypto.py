import os
import time
import threading
import telebot
from flask import Flask
import phong_crypto

BOT_TOKEN = os.environ.get("CRYPTO_BOT_TOKEN", "").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0").strip() or "0")

app = Flask(__name__)

@app.route('/')
def home():
    return "BOT CRYPTO MATRIX V2 (TP/SL + OKX FEE) DANG CHAY ON DINH 24/7!"

if not BOT_TOKEN:
    print("LOI: Chua dien CRYPTO_BOT_TOKEN tren Render!", flush=True)
else:
    bot = telebot.TeleBot(BOT_TOKEN)
    try:
        me = bot.get_me()
        print(f"DA KET NOI BOT THANH CONG: @{me.username}", flush=True)
        bot.remove_webhook()
    except Exception as e:
        print(f"LOI KET NOI TELEGRAM: {e}", flush=True)

    @bot.message_handler(commands=['start', 'baocao', 'vitien'])
    def gui_bao_cao(message):
        if ADMIN_ID != 0 and message.chat.id != ADMIN_ID:
            bot.reply_to(message, "⛔ Bot đang chạy thử nghiệm thuật toán nội bộ.")
            return
        bot.send_message(message.chat.id, "⏳ Đang quét ma trận từ OKX...")
        try:
            ket_qua = phong_crypto.xem_bao_cao_nhanh()
            bot.send_message(message.chat.id, ket_qua)
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Lỗi xử lý dữ liệu: {e}")

    @bot.message_handler(commands=['lichsu'])
    def gui_lich_su(message):
        if ADMIN_ID != 0 and message.chat.id != ADMIN_ID:
            return
        bot.send_message(message.chat.id, phong_crypto.xem_lich_su())

    def vong_lap_quet_tu_dong():
        while True:
            try:
                if ADMIN_ID != 0:
                    thong_bao = phong_crypto.chay_chu_ky_giao_dich()
                    if thong_bao:
                        bot.send_message(ADMIN_ID, thong_bao)
            except Exception as e:
                print(f"Loi vong lap: {e}", flush=True)
            time.sleep(120)

    threading.Thread(target=vong_lap_quet_tu_dong, daemon=True).start()
    threading.Thread(target=lambda: bot.infinity_polling(skip_pending=True), daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
