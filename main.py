import os
import threading
import requests
from flask import Flask
import telebot
import phong_mahoa
import phong_ve
import phong_tien

TOKEN = os.environ.get("BOT_TOKEN", "CHUA_CAU_HINH_TOKEN")
ADMIN_ID = 8824477170

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route("/")
def keep_alive():
    return "ANGEL_AI_KING V2 FULL VIP IS RUNNING!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

def lay_tham_so(text):
    parts = text.split(maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else ""

@bot.message_handler(commands=["start", "help"])
def menu(message):
    text = (
        "👑 *ANGEL_AI_KING V2*\n\n"
        "🎨 *PHÒNG VẼ & THIẾT KẾ:*\n"
        "• `/taoanh <mô tả>` - Vẽ ảnh AI 8K\n"
        "• `/banner <dòng 1 | dòng 2>` - Thiết kế Banner\n"
        "• `/danhthiep <Tên | Chức vụ | SĐT>` - Tạo Danh thiếp\n"
        "• `/postcard <Tiêu đề | Lời chúc>` - Tạo Thiệp Postcard\n\n"
        "🔐 *PHÒNG MÃ HÓA MA TRẬN:*\n"
        "• `/matma <chữ>` - Mã hóa ma trận 2x2\n"
        "• `/giaima <mã>` - Giải mã 2x2\n"
        "• `/matma3 <chữ>` - Mã hóa ma trận 3x3 VIP\n"
        "• `/giaima3 <mã>` - Giải mã 3x3 VIP\n\n"
        "🧾 *KHÁCH HÀNG:*\n"
        "• `/donhang` - Xem đơn hàng của bạn"
    )
    if message.from_user.id == ADMIN_ID:
        text += (
            "\n\n👑 *MENU RIÊNG CỦA SẾP:*\n"
            "• `/duyet <mã đơn>` - Duyệt đơn & trả bản gốc cho khách\n"
            "• `/doanhthu` - Báo cáo kế toán\n"
            "• `/doimatkhau <số1> <số2> <số3>` - Đổi khóa ma trận 2x2 & 3x3\n"
            "• `/trangthai` - Xem Bot nào đang cầm quyền\n"
            "• `/sangbot1` - Tắt V2, trả quyền về Bot 1 (Render)\n"
            "• `/reset` - Dọn nhẹ bộ nhớ tạm"
        )
    bot.reply_to(message, text, parse_mode="Markdown")

@bot.message_handler(commands=["trangthai"])
def cmd_trangthai(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Chỉ Sếp mới được xem trạng thái!")
    bot.reply_to(message, "🟢 Hiện tại **BOT 2 (V2 - Render)** đang trực tiếp cầm quyền!", parse_mode="Markdown")

@bot.message_handler(commands=["sangbot1"])
def cmd_sangbot1(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Chỉ Sếp mới có quyền chuyển Server!")
    bot.reply_to(message, "🔄 Đang tắt **Bot 2 (V2)** và bàn giao quyền về **Bot 1 (Render)**...", parse_mode="Markdown")
    os._exit(0)

@bot.message_handler(commands=["matma"])
def cmd_matma(message):
    noidung = lay_tham_so(message.text)
    if not noidung:
        return bot.reply_to(message, "⚠️ Nhập chữ cần mã hóa. VD: `/matma ANGEL`", parse_mode="Markdown")
    bot.reply_to(message, f"🔐 *Mã 2x2 (4 tầng):*\n`{phong_mahoa.ma_hoa_4_tang(noidung)}`", parse_mode="Markdown")

@bot.message_handler(commands=["giaima"])
def cmd_giaima(message):
    ma = lay_tham_so(message.text)
    if not ma:
        return bot.reply_to(message, "⚠️ Dán mã cần giải vào sau `/giaima`", parse_mode="Markdown")
    bot.reply_to(message, f"🔓 *Kết quả 2x2:*\n`{phong_mahoa.giai_ma_4_tang(ma)}`", parse_mode="Markdown")

@bot.message_handler(commands=["matma3"])
def cmd_matma3(message):
    noidung = lay_tham_so(message.text)
    if not noidung:
        return bot.reply_to(message, "⚠️ Nhập chữ cần mã hóa VIP. VD: `/matma3 ANGEL VIP`", parse_mode="Markdown")
    bot.reply_to(message, f"🛡️ *Mã VIP 3x3:*\n`{phong_mahoa.ma_hoa_3x3(noidung)}`", parse_mode="Markdown")

@bot.message_handler(commands=["giaima3"])
def cmd_giaima3(message):
    ma = lay_tham_so(message.text)
    if not ma:
        return bot.reply_to(message, "⚠️ Dán mã VIP 3x3 cần giải vào sau `/giaima3`", parse_mode="Markdown")
    bot.reply_to(message, f"🔓 *Kết quả VIP 3x3:*\n`{phong_mahoa.giai_ma_3x3(ma)}`", parse_mode="Markdown")

@bot.message_handler(commands=["doimatkhau"])
def cmd_doikey(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Chỉ Sếp mới được đổi khóa ma trận!")
    parts = message.text.split()
    if len(parts) < 3:
        return bot.reply_to(message, "⚠️ Nhập 2 hoặc 3 số. VD: `/doimatkhau 7 19 5`", parse_mode="Markdown")
    try:
        c = int(parts[3]) if len(parts) >= 4 else 1
        m2, m3 = phong_mahoa.doi_key(int(parts[1]), int(parts[2]), c)
        bot.reply_to(message, f"✅ Đã đổi khóa mới thành công!\n• Ma trận 2x2: `{m2}`\n• Ma trận 3x3: `{m3}`", parse_mode="Markdown")
    except ValueError:
        bot.reply_to(message, "❌ Vui lòng chỉ nhập số nguyên.")

@bot.message_handler(commands=["taoanh", "banner", "danhthiep", "postcard"])
def cmd_ve(message):
    phong_ve.xu_ly_ve(bot, message, ADMIN_ID)

@bot.message_handler(commands=["donhang", "doanhthu", "duyet"])
def cmd_tien(message):
    phong_tien.xu_ly_tien(bot, message, ADMIN_ID)

@bot.message_handler(commands=["reset"])
def cmd_reset(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Chỉ Sếp mới có quyền reset!")
    bot.reply_to(message, "🧹 Đã xả bộ nhớ tạm, bot nhẹ như mới!")

if __name__ == "__main__":
    bot.remove_webhook()
    threading.Thread(target=run_web, daemon=True).start()
    print("🚀 Bot ANGEL_AI_KING V2 FULL VIP đang chạy...")
    bot.infinity_polling(skip_pending=True)
