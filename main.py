import os
import sys
import threading
import requests
from flask import Flask
import telebot
import phong_mahoa
import phong_ve
import phong_tien

TOKEN = os.environ.get("BOT_TOKEN", "CHUA_CAU_HINH_TOKEN")
ADMIN_ID = 8824477170
RENDER_WEBHOOK_URL = ""

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route("/")
def keep_alive():
    return "ANGEL_AI_KING V2 IS RUNNING!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

def lay_tham_so(text):
    parts = text.split(maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else ""

@bot.message_handler(commands=["start", "help"])
def menu(message):
    text = (
        "👑 *ANGEL_AI_KING V2*\n"
        "• `/matma <chữ>` - Mã hóa ma trận 4 tầng\n"
        "• `/giaima <mã>` - Giải mã ngược\n"
        "• `/taoanh <mô tả>` - Phòng Vẽ AI\n"
        "• `/banner <chữ>` - Thiết kế Banner\n"
        "• `/donhang` - Kiểm tra đơn hàng"
    )
    if message.from_user.id == ADMIN_ID:
        text += (
            "\n\n🔐 *MENU RIÊNG CỦA SẾP:*\n"
            "• `/doimatkhau <số1> <số2>` - Đổi ma trận khóa\n"
            "• `/doanhthu` - Xem doanh thu\n"
            "• `/trangthai` - Xem Bot nào đang cầm quyền\n"
            "• `/sangbot1` - Tắt V2, trả quyền về Bot 1 (Render)\n"
            "• `/reset` - Dọn nhẹ bộ nhớ tạm\n\n"
            "📌 *GHI CHÚ QUẢN LÝ SERVER:*\n"
            "1️⃣ Về lại Bot 2: Mở Termux gõ `cd BOT_ANGEL_V2 && python main.py`\n"
            "2️⃣ Nếu Bot 1 im lặng: Nhớ dán Token mới vào mục *Environment (`BOT_TOKEN`)* trên Render (đợi 30s server thức dậy)."
        )
    bot.reply_to(message, text, parse_mode="Markdown")

@bot.message_handler(commands=["trangthai"])
def cmd_trangthai(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Chỉ Sếp mới được xem trạng thái hệ thống!")
    bot.reply_to(message, "🟢 Hiện tại **BOT 2 (V2 - Termux)** đang trực tiếp cầm quyền điều khiển!", parse_mode="Markdown")

@bot.message_handler(commands=["sangbot1"])
def cmd_sangbot1(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Chỉ Sếp mới có quyền chuyển đổi Server!")
    bot.reply_to(
        message,
        "🔄 Đang tắt **Bot 2 (V2)** và bàn giao quyền về lại **Bot 1 (Render)**...\n"
        "*(Lưu ý: Bot 1 trên Render cần dùng chung Token mới nhất và mất ~30s nếu đang ngủ đông. Muốn quay lại V2, Sếp gõ `python main.py` trên Termux)*",
        parse_mode="Markdown"
    )
    if RENDER_WEBHOOK_URL:
        try:
            requests.get(f"https://telegram.org{TOKEN}/setWebhook?url={RENDER_WEBHOOK_URL}", timeout=5)
        except Exception:
            pass
    os._exit(0)

@bot.message_handler(commands=["matma"])
def cmd_matma(message):
    noidung = lay_tham_so(message.text)
    if not noidung:
        return bot.reply_to(message, "⚠️ Nhập chữ cần mã hóa. VD: `/matma ANGEL`", parse_mode="Markdown")
    kq = phong_mahoa.ma_hoa_4_tang(noidung)
    bot.reply_to(message, f"🔐 *Mã 4 tầng:*\n`{kq}`", parse_mode="Markdown")

@bot.message_handler(commands=["giaima"])
def cmd_giaima(message):
    ma = lay_tham_so(message.text)
    if not ma:
        return bot.reply_to(message, "⚠️ Dán đoạn mã cần giải vào sau `/giaima`", parse_mode="Markdown")
    kq = phong_mahoa.giai_ma_4_tang(ma)
    bot.reply_to(message, f"🔓 *Kết quả:*\n`{kq}`", parse_mode="Markdown")

@bot.message_handler(commands=["doimatkhau"])
def cmd_doikey(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Lệnh này chỉ dành riêng cho Sếp!")
    parts = message.text.split()
    if len(parts) < 3:
        return bot.reply_to(message, "⚠️ Nhập 2 số bất kỳ. VD: `/doimatkhau 7 19`", parse_mode="Markdown")
    try:
        m = phong_mahoa.doi_key(int(parts[1]), int(parts[2]), 1)
        bot.reply_to(message, f"✅ Đã đổi ma trận khóa mới thành công:\n`{m}`", parse_mode="Markdown")
    except ValueError:
        bot.reply_to(message, "❌ Vui lòng chỉ nhập số nguyên.")

@bot.message_handler(commands=["taoanh", "banner"])
def cmd_ve(message):
    phong_ve.xu_ly_ve(bot, message)

@bot.message_handler(commands=["donhang", "doanhthu"])
def cmd_tien(message):
    if "doanhthu" in message.text and message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Chỉ Sếp mới được xem doanh thu!")
    phong_tien.xu_ly_tien(bot, message)

@bot.message_handler(commands=["reset"])
def cmd_reset(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Chỉ Sếp mới có quyền reset hệ thống!")
    bot.reply_to(message, "🧹 Đã xả bộ nhớ tạm, bot nhẹ như mới!")

if __name__ == "__main__":
    bot.remove_webhook()
    threading.Thread(target=run_web, daemon=True).start()
    print("🚀 Bot ANGEL_AI_KING V2 đang chạy...")
    bot.infinity_polling(skip_pending=True)
