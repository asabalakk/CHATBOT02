import os
import threading
from flask import Flask
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import phong_mahoa
import phong_ve
import phong_tien

TOKEN = os.environ.get("BOT_TOKEN", "CHUA_CAU_HINH_TOKEN")
ADMIN_ID = 8824477170

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

# Bộ nhớ tạm lưu trạng thái bấm nút của từng người (nhẹ, tự xóa khi dùng xong hoặc /reset)
TRANG_THAI_USER = {}

@app.route("/")
def keep_alive():
    return "ANGEL_AI_KING V2 INLINE UI IS RUNNING!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

def lay_tham_so(text):
    parts = text.split(maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else ""

def tao_ban_phim(user_id):
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("🎨 Vẽ Ảnh AI", callback_data="btn_taoanh"),
        InlineKeyboardButton("🖼️ Tạo Banner", callback_data="btn_banner"),
        InlineKeyboardButton("💳 Danh Thiếp", callback_data="btn_danhthiep"),
        InlineKeyboardButton("💌 Postcard", callback_data="btn_postcard"),
        InlineKeyboardButton("🔐 Mã Hóa 2x2", callback_data="btn_matma"),
        InlineKeyboardButton("🛡️ Mã VIP 3x3", callback_data="btn_matma3"),
        InlineKeyboardButton("🧾 Đơn Hàng", callback_data="btn_donhang")
    )
    if user_id == ADMIN_ID:
        kb.add(
            InlineKeyboardButton("📊 Doanh Thu (Sếp)", callback_data="btn_doanhthu"),
            InlineKeyboardButton("🔑 Đổi Khóa (Sếp)", callback_data="btn_doikhoa"),
            InlineKeyboardButton("🔄 Sang Bot 1 (Sếp)", callback_data="btn_sangbot1")
        )
    return kb

@bot.message_handler(commands=["start", "help"])
def menu(message):
    TRANG_THAI_USER.pop(message.from_user.id, None)
    text = (
        "👑 *ANGEL_AI_KING V2*\n\n"
        "👇 *Sếp/bạn chỉ cần chạm vào nút bên dưới để sử dụng ngay* (hoặc gõ lệnh `/` như cũ):"
    )
    if message.from_user.id == ADMIN_ID:
        text += "\n\n🔐 _Đã mở khóa hàng nút quản trị riêng của Sếp._"
    bot.reply_to(message, text, parse_mode="Markdown", reply_markup=tao_ban_phim(message.from_user.id))

@bot.callback_query_handler(func=lambda call: True)
def xu_ly_nut_bam(call):
    uid = call.from_user.id
    data = call.data
    bot.answer_callback_query(call.id)

    if data == "btn_donhang":
        call.message.from_user = call.from_user
        call.message.text = "/donhang"
        return phong_tien.xu_ly_tien(bot, call.message, ADMIN_ID)

    if data == "btn_doanhthu":
        if uid != ADMIN_ID:
            return bot.send_message(call.message.chat.id, "⛔ Chỉ Sếp mới được xem doanh thu!")
        call.message.from_user = call.from_user
        call.message.text = "/doanhthu"
        return phong_tien.xu_ly_tien(bot, call.message, ADMIN_ID)

    if data == "btn_sangbot1":
        if uid != ADMIN_ID:
            return bot.send_message(call.message.chat.id, "⛔ Chỉ Sếp mới có quyền chuyển Server!")
        bot.send_message(call.message.chat.id, "🔄 Đang tắt **Bot 2 (V2)** và bàn giao quyền về **Bot 1 (Render)**...", parse_mode="Markdown")
        os._exit(0)

    huong_dan = {
        "btn_taoanh": ("taoanh", "🎨 Nhập mô tả ảnh muốn vẽ (VD: `3D thiên sứ cánh vàng, ánh sáng rực rỡ`):"),
        "btn_banner": ("banner", "🖼️ Nhập nội dung Banner cách nhau dấu `|` (VD: `ANGEL CAFE | Giảm giá 50% khai trương`):"),
        "btn_danhthiep": ("danhthiep", "💳 Nhập thông tin Danh Thiếp cách nhau dấu `|` (VD: `Sếp Thịnh | CEO Angel | 0909.888.999`):"),
        "btn_postcard": ("postcard", "💌 Nhập lời chúc Postcard cách nhau dấu `|` (VD: `Chúc Mừng Sinh Nhật | Vạn Sự Như Ý`):"),
        "btn_matma": ("matma", "🔐 Nhập chữ muốn mã hóa 2x2 (hoặc dán mã cần giải vào đây):"),
        "btn_matma3": ("matma3", "🛡️ Nhập chữ muốn mã hóa VIP 3x3 (hoặc dán mã VIP cần giải vào đây):"),
        "btn_doikhoa": ("doikhoa", "🔑 Nhập 3 số nguyên bất kỳ cách nhau dấu cách (VD: `7 19 5`):")
    }

    if data in huong_dan:
        if data == "btn_doikhoa" and uid != ADMIN_ID:
            return bot.send_message(call.message.chat.id, "⛔ Chỉ Sếp mới được đổi khóa ma trận!")
        che_do, loi_nhac = huong_dan[data]
        TRANG_THAI_USER[uid] = che_do
        bot.send_message(call.message.chat.id, loi_nhac, parse_mode="Markdown")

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
    TRANG_THAI_USER.clear()
    bot.reply_to(message, "🧹 Đã xả toàn bộ bộ nhớ tạm, bot nhẹ như mới!")

# Bắt tin nhắn văn bản thường sau khi khách vừa bấm nút
@bot.message_handler(func=lambda m: m.text and not m.text.startswith("/"))
def xu_ly_nhap_lieu_sau_nut(message):
    uid = message.from_user.id
    che_do = TRANG_THAI_USER.pop(uid, None)
    if not che_do:
        return bot.reply_to(message, "👇 Sếp/bạn hãy chọn một chức năng bên dưới nhé:", reply_markup=tao_ban_phim(uid))

    noi_dung = message.text.strip()
    if che_do in ("taoanh", "banner", "danhthiep", "postcard"):
        message.text = f"/{che_do} {noi_dung}"
        return phong_ve.xu_ly_ve(bot, message, ADMIN_ID)

    if che_do == "matma":
        if noi_dung.endswith("=") and len(noi_dung) >= 8:
            return bot.reply_to(message, f"🔓 *Kết quả giải mã 2x2:*\n`{phong_mahoa.giai_ma_4_tang(noi_dung)}`", parse_mode="Markdown")
        return bot.reply_to(message, f"🔐 *Mã 2x2 (4 tầng):*\n`{phong_mahoa.ma_hoa_4_tang(noi_dung)}`", parse_mode="Markdown")

    if che_do == "matma3":
        if noi_dung.endswith("=") and len(noi_dung) >= 8:
            return bot.reply_to(message, f"🔓 *Kết quả giải mã VIP 3x3:*\n`{phong_mahoa.giai_ma_3x3(noi_dung)}`", parse_mode="Markdown")
        return bot.reply_to(message, f"🛡️ *Mã VIP 3x3:*\n`{phong_mahoa.ma_hoa_3x3(noi_dung)}`", parse_mode="Markdown")

    if che_do == "doikhoa" and uid == ADMIN_ID:
        message.text = f"/doimatkhau {noi_dung}"
        return cmd_doikey(message)

if __name__ == "__main__":
    bot.remove_webhook()
    threading.Thread(target=run_web, daemon=True).start()
    print("🚀 Bot ANGEL_AI_KING V2 INLINE UI đang chạy...")
    bot.infinity_polling(skip_pending=True)
