import phong_baove
import phong_phapche
import os
import threading
from flask import Flask
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import phong_mahoa
import phong_ve
import phong_web
import phong_tietkiem
import phong_tien
import phong_crypto
import json

TOKEN = os.environ.get("BOT_TOKEN", "CHUA_CAU_HINH_TOKEN")
ADMIN_ID = 8824477170

bot = telebot.TeleBot(TOKEN)

from datetime import datetime, timezone, timedelta
NHAT_KY_FILE = "nhat_ky_bot.json"
try:
    NHAT_KY_LOGS = json.load(open(NHAT_KY_FILE, encoding="utf-8")) if os.path.exists(NHAT_KY_FILE) else []
except Exception:
    NHAT_KY_LOGS = []

def ghi_nhat_ky(user, hanh_dong):
    try:
        tz_vn = timezone(timedelta(hours=7))
        now_str = datetime.now(tz_vn).strftime("%H:%M:%S %d/%m")
        uid = getattr(user, "id", 0)
        uname = getattr(user, "first_name", "Khách") or "Khách"
        role = "👑 Sếp" if uid == ADMIN_ID else "👤 Khách"
        dong = f"[{now_str}] {role} {uname} (`{uid}`): {hanh_dong}"
        NHAT_KY_LOGS.append(dong)
        try:
            json.dump(NHAT_KY_LOGS[-50:], open(NHAT_KY_FILE, "w", encoding="utf-8"), ensure_ascii=False)
        except Exception:
            pass
        if len(NHAT_KY_LOGS) > 50:
            NHAT_KY_LOGS.pop(0)
        kho_id = getattr(phong_tietkiem, "STORAGE_GROUP_ID", 0)
        if kho_id and uid != ADMIN_ID:
            bot.send_message(kho_id, f"📋 *NHẬT KÝ:* {dong}", parse_mode="Markdown")
    except Exception:
        pass

@bot.message_handler(commands=["crypto"])
def cmd_crypto_admin(message):
    if message.from_user.id == ADMIN_ID:
        bot.reply_to(message, phong_crypto.xem_bao_cao_nhanh(), reply_markup=tao_ban_phim(ADMIN_ID))

@bot.message_handler(commands=["nhatky"])
def cmd_nhat_ky(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Lệnh này chỉ dành riêng cho Giám Đốc Điều Hành!")
    if not NHAT_KY_LOGS:
        return bot.reply_to(message, "📋 *NHẬT KÝ HOẠT ĐỘNG:* Chưa có tương tác nào mới từ lúc khởi động server.", parse_mode="Markdown")
    ds = "\n".join(NHAT_KY_LOGS[-15:])
    bot.reply_to(message, f"📋 *NHẬT KÝ 15 HOẠT ĐỘNG GẦN NHẤT:*\n\n{ds}", parse_mode="Markdown")

import re
import html

def lam_dep_text(text):
    if not isinstance(text, str):
        return text
    text = html.escape(text)
    text = re.sub(r'^#{1,6}\s*(.+)$', r'<b>\1</b>', text, flags=re.MULTILINE)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'(?<!\*)\*([^*\n]+?)\*(?!\*)', r'<i>\1</i>', text)
    text = re.sub(r'`([^`\n]+?)`', r'<code>\1</code>', text)
    return text

_orig_send = bot.send_message
def _safe_send(chat_id, text, *args, **kwargs):
    if kwargs.get("parse_mode") == "Markdown":
        kwargs["parse_mode"] = "HTML"
        text = lam_dep_text(text)
    try:
        return _orig_send(chat_id, text, *args, **kwargs)
    except Exception:
        kwargs.pop("parse_mode", None)
        clean_plain = re.sub(r'<[^>]+>', '', str(text))
        return _orig_send(chat_id, html.unescape(clean_plain), *args, **kwargs)
bot.send_message = _safe_send

_orig_reply = bot.reply_to
def _safe_reply(message, text, *args, **kwargs):
    if kwargs.get("parse_mode") == "Markdown":
        kwargs["parse_mode"] = "HTML"
        text = lam_dep_text(text)
    try:
        return _orig_reply(message, text, *args, **kwargs)
    except Exception:
        kwargs.pop("parse_mode", None)
        clean_plain = re.sub(r'<[^>]+>', '', str(text))
        return _orig_reply(message, html.unescape(clean_plain), *args, **kwargs)
bot.reply_to = _safe_reply

import phong_web as _pw
app = Flask(__name__)

TRANG_THAI_USER = {}
QUAN_TAM_NGHI = False

@app.route("/ping")
def keep_alive():
    return "ANGEL_AI_KING V2 COMPLETE EDITION IS RUNNING!"
_pw.khoi_tao_web(app)

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

def lay_tham_so(text):
    parts = text.split(maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else ""

def kiem_tra_mo_cua(message):
    if QUAN_TAM_NGHI and message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "😴 *Quán ANGEL AI đang tạm nghỉ ngơi.* Quý khách vui lòng quay lại sau ít phút nhé!", parse_mode="Markdown")
        return False
    return True

def tao_ban_phim(user_id):
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("🎨 Vẽ Ảnh AI", callback_data="btn_taoanh"),
        InlineKeyboardButton("🖼️ Tạo Banner", callback_data="btn_banner"),
        InlineKeyboardButton("🎨 Tạo Logo", callback_data="btn_logo"),
        InlineKeyboardButton("📋 Tạo Menu", callback_data="btn_menu"),
        InlineKeyboardButton("💳 Danh Thiếp", callback_data="btn_danhthiep"),
        InlineKeyboardButton("💌 Postcard", callback_data="btn_postcard"),
        InlineKeyboardButton("✍️ Viết Content", callback_data="btn_content"),
        InlineKeyboardButton("🎬 Kịch Bản Video", callback_data="btn_kichban"),
        InlineKeyboardButton("🔐 Mã Hóa 2x2", callback_data="btn_matma"),
        InlineKeyboardButton("🛡️ Mã VIP 3x3", callback_data="btn_matma3"),
        InlineKeyboardButton("🧾 Đơn Hàng", callback_data="btn_donhang"),
        InlineKeyboardButton("⚖️ Điều Khoản", callback_data="btn_dieukhoan"),
        InlineKeyboardButton("📜 Giấy Phép", callback_data="btn_giayphep")
    )
    if user_id == ADMIN_ID:
        nut_nghi = "🟢 Mở Tiếp Khách" if QUAN_TAM_NGHI else "⏸️ Tạm Nghỉ Quán"
        kb.add(
            InlineKeyboardButton("🎬 Tạo Video AI", callback_data="btn_taovideo"),
        InlineKeyboardButton("📊 Doanh Thu (Sếp)", callback_data="btn_doanhthu"),
        InlineKeyboardButton("📈 Crypto V4 (Sếp)", callback_data="btn_crypto"),
            InlineKeyboardButton(nut_nghi, callback_data="btn_nghi"),
            InlineKeyboardButton("🔑 Đổi Khóa (Sếp)", callback_data="btn_doikhoa"),
            InlineKeyboardButton("🔄 Sang Bot 1 (Sếp)", callback_data="btn_sangbot1"),
            InlineKeyboardButton("💾 Lưu Ảnh (Sếp)", callback_data="btn_luuanh"),
            InlineKeyboardButton("📂 Kho Ảnh 0đ (Sếp)", callback_data="btn_khoanh"),
            InlineKeyboardButton("📊 Web Số Liệu (Sếp)", url="https://chatbot02-gbnw.onrender.com"),
            InlineKeyboardButton("🔐 Đổi Pass Web (Sếp)", callback_data="btn_passweb")
        )
    return kb

@bot.message_handler(content_types=["photo"])
def nhan_anh_chan_dung(message):
    if message.chat.type == "private":
        phong_ve.last_user_media[message.chat.id] = message.photo[-1].file_id
        bot.reply_to(message, "📸 **Đã nhận ảnh chân dung!**\n👉 Gõ `/danhthiep Tên Của Bạn | Chức Vụ | Số Điện Thoại` để ghép ngay ảnh này lên danh thiếp VIP nhé!", parse_mode="Markdown")

@bot.message_handler(commands=["start", "help"])
def menu(message):
    if not kiem_tra_mo_cua(message):
        return
    TRANG_THAI_USER.pop(message.from_user.id, None)
    tt_quan = "🔴 ĐANG TẠM NGHỈ" if QUAN_TAM_NGHI else "🟢 ĐANG MỞ CỬA"
    text = (
        f"👑 *ANGEL_AI_KING V2* ({tt_quan})\n\n"
        "👇 *Chạm vào nút bên dưới để sử dụng ngay:*"
    )
    if message.from_user.id == ADMIN_ID:
        text += "\n\n🔐 _Đã mở khóa bảng điều khiển Admin của Sếp._"
    bot.reply_to(message, text, parse_mode="Markdown", reply_markup=tao_ban_phim(message.from_user.id))

@bot.callback_query_handler(func=lambda call: call.data.startswith("btn_kn_"))
def cb_khieu_nai_don(call):
    ma_don = call.data.replace("btn_kn_", "")
    TRANG_THAI_USER[call.from_user.id] = f"kn_{ma_don}"
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, f"📩 **KHIẾU NẠI ĐƠN HÀNG #{ma_don}**\nVui lòng nhập nội dung phản ánh của bạn bên dưới:", parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data in ["btn_luuanh", "btn_khoanh"] or call.data.startswith("layanh_"))
def cb_tiet_kiem(call):
    phong_tietkiem.xu_ly_nut_tiet_kiem(bot, call)

@bot.callback_query_handler(func=lambda call: True)
def xu_ly_nut_bam(call):
    global QUAN_TAM_NGHI
    uid = call.from_user.id
    data = call.data
    bot.answer_callback_query(call.id)

    if QUAN_TAM_NGHI and uid != ADMIN_ID:
        return bot.send_message(call.message.chat.id, "😴 *Quán ANGEL AI đang tạm nghỉ.* Quý khách vui lòng quay lại sau nhé!", parse_mode="Markdown")

    if data == "btn_nghi":
        if uid != ADMIN_ID:
            return
        QUAN_TAM_NGHI = not QUAN_TAM_NGHI
        trang_thai = "⏸️ Đã bật chế độ **TẠM NGHỈ** (Khách nhắn sẽ nhận thông báo nghỉ)." if QUAN_TAM_NGHI else "🟢 Đã mở lại chế độ **TIẾP KHÁCH** bình thường!"
        return bot.send_message(call.message.chat.id, trang_thai, parse_mode="Markdown", reply_markup=tao_ban_phim(uid))

    if data in ("btn_dieukhoan", "btn_giayphep"):
        call.message.from_user = call.from_user
        call.message.text = "/dieukhoan" if data == "btn_dieukhoan" else "/giayphep"
        return phong_phapche.chay_phong_phapche(bot, call.message)

    if data == "btn_crypto":
        if uid == ADMIN_ID:
            bot.send_message(call.message.chat.id, phong_crypto.xem_bao_cao_nhanh(), reply_markup=tao_ban_phim(uid))
        return

    if data == "btn_donhang":
        call.message.from_user = call.from_user
        call.message.text = "/donhang"
        return phong_tien.xu_ly_tien(bot, call.message, ADMIN_ID)

    if data == "btn_doanhthu":
        if uid != ADMIN_ID:
            return
        call.message.from_user = call.from_user
        call.message.text = "/doanhthu"
        return phong_tien.xu_ly_tien(bot, call.message, ADMIN_ID)

    if data == "btn_sangbot1":
        if uid != ADMIN_ID:
            return
        bot.send_message(call.message.chat.id, "🔄 Đang tắt **Bot 2 (V2)** và bàn giao quyền về **Bot 1 (Render)**...", parse_mode="Markdown")
        os._exit(0)

    huong_dan = {
        "btn_taovideo": ("taovideo", "🎬 Nhập mô tả video muốn tạo (VD: `chiếc xe siêu sang chạy dưới bầu trời đầy sao`):"),
    "btn_taoanh": ("taoanh", "🎨 Nhập mô tả ảnh muốn vẽ (VD: `3D thiên sứ cánh vàng`):"),
        "btn_banner": ("banner", "🖼️ Nhập nội dung Banner cách nhau dấu `|` (VD: `ANGEL CAFE | Giảm 50%`):"),
        "btn_menu": ("menu", "📋 Nhập tên quán và các món cách nhau dấu `|` (VD: `ANGEL CAFE | Cà phê đen 20k | Cà phê sữa 25k`):"),
        "btn_logo": ("logo", "🎨 Nhập Tên thương hiệu & Mô tả Logo cách nhau dấu `|` (VD: `ANGEL AI | Đôi cánh thiên thần vàng kim sang trọng`):"),
        "btn_danhthiep": ("danhthiep", "💳 Nhập Danh Thiếp cách nhau dấu `|` (VD: `Sếp Thịnh | CEO Angel | 0909.888.999`):"),
        "btn_postcard": ("postcard", "💌 Nhập lời chúc Postcard cách nhau dấu `|` (VD: `Chúc Mừng | Vạn Sự Như Ý`):"),
        "btn_content": ("content", "✍️ Nhập sản phẩm/ý tưởng muốn viết bài quảng cáo:"),
        "btn_kichban": ("kichban", "🎬 Nhập chủ đề video TikTok/Reels/Shorts muốn lên kịch bản & xuất Prompt AI (VD: `Review quán cafe sân vườn chill`):"),
        "btn_matma": ("matma", "🔐 Nhập chữ muốn mã hóa 2x2 (hoặc dán mã cần giải vào đây):"),
        "btn_matma3": ("matma3", "🛡️ Nhập chữ muốn mã hóa VIP 3x3 (hoặc dán mã VIP cần giải vào đây):"),
        "btn_passweb": ("passweb", "🔐 Nhập tài khoản (`sep` hoặc `nhanvien`) và mật khẩu mới cách nhau dấu cách (VD: `sep 99998888` hoặc `nhanvien 654321`):" ),
        "btn_doikhoa": ("doikhoa", "🔑 Nhập 3 số nguyên cách nhau dấu cách (VD: `7 19 5`):")
    }

    if data in huong_dan:
        if data == "btn_doikhoa" and uid != ADMIN_ID:
            return
        che_do, loi_nhac = huong_dan[data]
        TRANG_THAI_USER[uid] = che_do
        bot.send_message(call.message.chat.id, loi_nhac, parse_mode="Markdown")

@bot.message_handler(commands=["tamnghi", "tiepkhach"])
def cmd_nghi(message):
    global QUAN_TAM_NGHI
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Chỉ Sếp mới được bật/tắt quán!")
    QUAN_TAM_NGHI = "tamnghi" in message.text.lower()
    tt = "⏸️ Đã bật **TẠM NGHỈ**!" if QUAN_TAM_NGHI else "🟢 Đã mở lại **TIẾP KHÁCH**!"
    bot.reply_to(message, tt, parse_mode="Markdown")

@bot.message_handler(commands=["trangthai"])
def cmd_trangthai(message):
    if message.from_user.id != ADMIN_ID:
        return
    bot.reply_to(message, "🟢 **BOT 2 (V2 - Render)** đang hoạt động ổn định!", parse_mode="Markdown")

@bot.message_handler(commands=["sangbot1"])
def cmd_sangbot1(message):
    if message.from_user.id != ADMIN_ID:
        return
    bot.reply_to(message, "🔄 Đang tắt **Bot 2 (V2)** và bàn giao quyền về **Bot 1 (Render)**...", parse_mode="Markdown")
    os._exit(0)

@bot.message_handler(commands=["matma", "giaima", "matma3", "giaima3"])
def cmd_mahoa(message):
    if not kiem_tra_mo_cua(message):
        return
    cmd = message.text.split()[0].lower().split("@")[0]
    nd = lay_tham_so(message.text)
    if not nd:
        return bot.reply_to(message, "⚠️ Vui lòng nhập nội dung sau lệnh!")
    if cmd == "/matma":
        bot.reply_to(message, f"🔐 *Mã 2x2:*\n`{phong_mahoa.ma_hoa_4_tang(nd)}`", parse_mode="Markdown")
    elif cmd == "/giaima":
        bot.reply_to(message, f"🔓 *Giải mã 2x2:*\n`{phong_mahoa.giai_ma_4_tang(nd)}`", parse_mode="Markdown")
    elif cmd == "/matma3":
        bot.reply_to(message, f"🛡️ *Mã VIP 3x3:*\n`{phong_mahoa.ma_hoa_3x3(nd)}`", parse_mode="Markdown")
    elif cmd == "/giaima3":
        bot.reply_to(message, f"🔓 *Giải mã VIP 3x3:*\n`{phong_mahoa.giai_ma_3x3(nd)}`", parse_mode="Markdown")

@bot.message_handler(commands=["passweb"])
def xu_ly_passweb(message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split()
    if len(parts) < 3 or parts[1].lower() not in ("sep", "nhanvien"):
        return bot.reply_to(message, "⚠️ Sai cú pháp! Nhập: `/passweb sep mat_khau_moi` hoặc `/passweb nhanvien mat_khau_moi`", parse_mode="Markdown")
    acc = parts[1].lower()
    mk = parts[2].strip()
    phong_web.doi_pass_web(acc, mk)
    bot.reply_to(message, f"✅ Đã đổi mật khẩu Web cho tài khoản `{acc}` thành: `{mk}`", parse_mode="Markdown")

@bot.message_handler(commands=["doimatkhau"])
def cmd_doikey(message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split()
    if len(parts) < 3:
        return bot.reply_to(message, "⚠️ Nhập 2 hoặc 3 số. VD: `/doimatkhau 7 19 5`", parse_mode="Markdown")
    try:
        c = int(parts[3]) if len(parts) >= 4 else 1
        m2, m3 = phong_mahoa.doi_key(int(parts[1]), int(parts[2]), c)
        bot.reply_to(message, f"✅ Đã đổi khóa mới!\n• 2x2: `{m2}`\n• 3x3: `{m3}`", parse_mode="Markdown")
    except ValueError:
        bot.reply_to(message, "❌ Chỉ nhập số nguyên.")

@bot.message_handler(commands=["video", "taovideo"])
def cmd_video_sep(message):
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "⛔ Tính năng Tạo Video AI hiện chỉ mở riêng cho Sếp!")
    phong_ve.xu_ly_video(bot, message, ADMIN_ID)

@bot.message_handler(commands=["taoanh", "lego", "banner", "logo", "thucdon", "danhthiep", "postcard", "menu"])
def cmd_ve(message):
    if not kiem_tra_mo_cua(message):
        return
    txt_low = (message.text or "").lower()
    if "4k" in txt_low or "8k" in txt_low:
        bot.reply_to(message, "💡 **Mẹo Phòng Tiết Kiệm:** Ảnh 4K/8K tốn gấp 3 lần ảnh thường. Nếu Sếp chỉ đăng Facebook hoặc Story thì lần sau bỏ chữ 4K/8K đi cho đỡ tốn tiền mà Facebook vẫn nén như nhau nhé!", parse_mode="Markdown")
    if message.text.startswith("/thucdon"):
        message.text = message.text.replace("/thucdon", "/menu", 1)
    if message.text and message.text.startswith("/taovideo"):
        if message.from_user.id != ADMIN_ID:
            return bot.reply_to(message, "⛔ Tính năng Tạo Video AI hiện chỉ mở riêng cho Sếp!")
        return phong_ve.xu_ly_video(bot, message, ADMIN_ID)
    phong_ve.xu_ly_ve(bot, message, ADMIN_ID)

@bot.message_handler(commands=["luuanh", "luuvid", "layanh", "layvid", "dsanh", "dsvid"])
def cmd_tiet_kiem(message):
    phong_tietkiem.xu_ly_tiet_kiem(bot, message, ADMIN_ID)

@bot.message_handler(commands=["content", "kichban", "reels"])
def cmd_content(message):
    if not kiem_tra_mo_cua(message):
        return
    phong_ve.xu_ly_content(bot, message, ADMIN_ID)

@bot.message_handler(commands=["donhang", "doanhthu", "duyet"])
def cmd_tien(message):
    phong_tien.xu_ly_tien(bot, message, ADMIN_ID)

@bot.message_handler(commands=["reset"])
def cmd_reset(message):
    if message.from_user.id != ADMIN_ID:
        return
    TRANG_THAI_USER.clear()
    bot.reply_to(message, "🧹 Đã xả sạch bộ nhớ tạm!")

@bot.message_handler(commands=["dieukhoan", "baomat", "canhbao", "khieu_nai", "giayphep"])
def cmd_phapche(message):
    phong_phapche.chay_phong_phapche(bot, message)

@bot.message_handler(func=lambda m: m.text and not m.text.startswith("/"))
def xu_ly_nhap_lieu_sau_nut(message):
    if not kiem_tra_mo_cua(message):
        return
    uid = message.from_user.id
    che_do = TRANG_THAI_USER.pop(uid, None)
    if not che_do:
        return bot.reply_to(message, "👇 Sếp/bạn hãy chọn một dịch vụ bên dưới nhé:", reply_markup=tao_ban_phim(uid))

    noi_dung = message.text.strip()
    if che_do in ("taoanh", "lego", "video", "taovideo", "banner", "logo", "danhtiep", "postcard", "menu", "thucdon"):
        ok_hm, msg_hm = phong_baove.kiem_tra_han_muc_khach(message.from_user.id, ADMIN_ID)
        if not ok_hm:
            bot.reply_to(message, msg_hm, parse_mode="Markdown")
            return
    if che_do in ("taoanh", "lego", "video", "taovideo", "banner", "logo", "danhthiep", "postcard", "menu", "content", "kichban", "matma", "matma3"):
        hop_le, canh_bao = phong_phapche.kiemtra_phapche_ok(noi_dung)
        if not hop_le:
            return bot.reply_to(message, canh_bao, parse_mode="Markdown")

    if che_do in ("taoanh", "lego", "video", "taovideo", "banner", "logo", "danhthiep", "postcard", "menu"):
        message.text = f"/{che_do} {noi_dung}"
        if che_do in ("taovideo", "video"):
            if message.from_user.id != ADMIN_ID:
                return bot.reply_to(message, "⛔ Tính năng Tạo Video AI hiện chỉ mở riêng cho Sếp!")
            return phong_ve.xu_ly_video(bot, message, ADMIN_ID)
        return phong_ve.xu_ly_ve(bot, message, ADMIN_ID)

    if che_do in ("content", "kichban"):
        message.text = f"/{che_do} {noi_dung}"
        return phong_ve.xu_ly_content(bot, message, ADMIN_ID)

    if che_do == "matma":
        if noi_dung.endswith("=") and len(noi_dung) >= 8:
            return bot.reply_to(message, f"🔓 *Giải mã 2x2:*\n`{phong_mahoa.giai_ma_4_tang(noi_dung)}`", parse_mode="Markdown")
        return bot.reply_to(message, f"🔐 *Mã 2x2:*\n`{phong_mahoa.ma_hoa_4_tang(noi_dung)}`", parse_mode="Markdown")

    if che_do == "matma3":
        if noi_dung.endswith("=") and len(noi_dung) >= 8:
            return bot.reply_to(message, f"🔓 *Giải mã VIP 3x3:*\n`{phong_mahoa.giai_ma_3x3(noi_dung)}`", parse_mode="Markdown")
        return bot.reply_to(message, f"🛡️ *Mã VIP 3x3:*\n`{phong_mahoa.ma_hoa_3x3(noi_dung)}`", parse_mode="Markdown")

    if che_do.startswith("kn_"):
        ma_don = che_do.replace("kn_", "")
        message.text = f"/khieu_nai [Đơn #{ma_don}] {noi_dung}"
        return phong_phapche.xu_ly_lenh_phapche(bot, message, ADMIN_ID)
    if che_do == "passweb" and uid == ADMIN_ID:
        message.text = f"/passweb {noi_dung}"
        return xu_ly_passweb(message)
    if che_do == "doikhoa" and uid == ADMIN_ID:
        message.text = f"/doimatkhau {noi_dung}"
        return cmd_doikey(message)

if __name__ == "__main__":
    bot.remove_webhook()
    threading.Thread(target=run_web, daemon=True).start()
    print("🚀 Bot ANGEL_AI_KING V2 COMPLETE EDITION đang chạy...")
    bot.infinity_polling(skip_pending=True)
