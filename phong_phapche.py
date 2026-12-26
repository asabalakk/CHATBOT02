import phong_web
import os
import time
import hashlib
import telebot

# Lấy ADMIN_ID từ biến môi trường Render (mặc định 0 nếu chưa cài)
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

# Bộ nhớ chống spam khiếu nại: {user_id: thoi_gian_gui_cuoi}
LICH_SU_KHIEU_NAI = {}
THOI_GIAN_CHO_KHIEU_NAI = 600  # 600 giây = 10 phút

# Danh sách từ khóa cấm (Sếp có thể thêm bớt tùy ý)
TU_KHOA_CAM = [
    "hack", "ddos", "tan cong", "tấn công", "pha hoai", "phá hoại",
    "lua dao", "lừa đảo", "ma tuy", "ma túy", "vu khi", "vũ khí",
    "khung bo", "khủng bố", "18+", "sex", "khieu dam", "khiêu dâm",
    "phan dong", "phản động", "chong pha", "chống phá", "bomb", "ransomware"
]

def kiemtra_phapche_ok(noi_dung: str) -> tuple[bool, str]:
    """
    Hàm gác cổng: Kiểm tra nội dung trước khi cho phép vẽ ảnh hoặc mã hóa.
    Trả về: (True/False, Lý do nếu bị chặn)
    """
    if not noi_dung:
        return True, ""
    
    text_lower = noi_dung.lower()
    for tu_cam in TU_KHOA_CAM:
        if tu_cam in text_lower:
            return False, (
                f"🚫 **CẢNH BÁO PHÁP CHẾ T02**\n"
                f"Nội dung chứa từ khóa bị cấm (`{tu_cam}`).\n"
                f"Hệ thống tự động chặn để bảo vệ an toàn và tuân thủ điều khoản sử dụng!"
            )
    return True, ""

def tao_ma_giay_phep(user_id: int) -> str:
    """Tạo mã License Key độc quyền dựa trên ID người dùng và ADMIN_ID"""
    raw = f"ANGEL_T02_{user_id}_{ADMIN_ID}_2026"
    ma_hash = hashlib.sha256(raw.encode()).hexdigest()[:10].upper()
    return f"T02-LIC-{user_id}-{ma_hash}"

def xoa_bo_nho_phapche():
    """Dùng khi gọi lệnh /reset"""
    LICH_SU_KHIEU_NAI.clear()

def chay_phong_phapche(bot: telebot.TeleBot, message):
    """Xử lý toàn bộ 5 lệnh của Phòng Pháp Chế"""
    text = (message.text or "").strip()
    parts = text.split(maxsplit=1)
    lenh = parts[0].lower().split("@")[0]
    noi_dung = parts[1].strip() if len(parts) > 1 else ""
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name or "Khách"

    # 1. LỆNH /dieukhoan
    if lenh == "/dieukhoan":
        msg = (
            "⚖️ **ĐIỀU KHOẢN SỬ DỤNG CHATBOT T02**\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "1️⃣ **Mục đích sử dụng:** Bot T02 cung cấp công cụ AI sáng tạo & mã hóa phục vụ học tập, công việc và giải trí hợp pháp.\n"
            "2️⃣ **Miễn trừ trách nhiệm:** Ban quản trị không chịu trách nhiệm pháp lý nếu người dùng tự ý sử dụng tính năng mã hóa hoặc tạo ảnh vào mục đích vi phạm pháp luật.\n"
            "3️⃣ **Quy tắc an toàn:** Nghiêm cấm sử dụng bot để tấn công, phá hoại hệ thống khác. Chỉ được phép kiểm thử trên dữ liệu cá nhân của chính bạn.\n\n"
            "✅ *Việc bạn tiếp tục sử dụng bot đồng nghĩa với việc bạn đã đọc và đồng ý toàn bộ điều khoản trên.*"
        )
        bot.reply_to(message, msg, parse_mode="Markdown")

    # 2. LỆNH /baomat
    elif lenh == "/baomat":
        msg = (
            "🛡️ **CHÍNH SÁCH BẢO MẬT THÔNG TIN - T02**\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "🔒 **Không lưu trữ mật khẩu:** Hệ thống tuyệt đối không lưu lại khóa bí mật cá nhân hay tin nhắn riêng tư của bạn.\n"
            "🧬 **Độc quyền dữ liệu:** Mọi chuỗi mã hóa ma trận do bạn tạo ra thuộc quyền sở hữu của riêng bạn, bot không chia sẻ cho bất kỳ bên thứ ba nào.\n"
            "🧹 **Quyền xóa sạch dấu vết:** Bạn có thể gõ lệnh `/reset` bất cứ lúc nào để xóa trắng bộ nhớ phiên làm việc ngay lập tức."
        )
        bot.reply_to(message, msg, parse_mode="Markdown")

    # 3. LỆNH /canhbao
    elif lenh == "/canhbao":
        msg = (
            "🚨 **QUY ĐỊNH KIỂM DUYỆT NỘI DUNG T02**\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "Hệ thống gác cổng tự động sẽ **chặn ngay lập tức** các yêu cầu vẽ ảnh (`/taoanh`, `/banner`) hoặc mã hóa (`/matma`, `/matma3`) có chứa:\n"
            "• Nội dung bạo lực, thù ghét, kích động hoặc vi phạm pháp luật.\n"
            "• Nội dung nhạy cảm 18+, đồi trụy.\n"
            "• Mã độc, lừa đảo, tấn công mạng (Hack/DDoS).\n\n"
            "⚠️ *Cố tình vi phạm nhiều lần có thể dẫn đến khóa quyền truy cập hệ thống.*"
        )
        bot.reply_to(message, msg, parse_mode="Markdown")

    # 4. LỆNH /khieu_nai
    elif lenh == "/khieu_nai":
        if not noi_dung:
            bot.reply_to(
                message,
                "📝 **GỬI KHIẾU NẠI / BÁO LỖI TỚI GIÁM ĐỐC T02**\n"
                "Vui lòng nhập nội dung theo cú pháp:\n"
                "`/khieu_nai [Nội dung phản ánh của bạn]`\n"
                "*(Ví dụ: `/khieu_nai Bot chưa trả ảnh đơn hàng #102`)*",
                parse_mode="Markdown"
            )
            return

        # Kiểm tra chống spam 10 phút
        now = time.time()
        last_time = LICH_SU_KHIEU_NAI.get(user_id, 0)
        if user_id != ADMIN_ID and (now - last_time) < THOI_GIAN_CHO_KHIEU_NAI:
            phut_con_lai = int((THOI_GIAN_CHO_KHIEU_NAI - (now - last_time)) / 60) + 1
            bot.reply_to(
                message,
                f"⏳ Bạn vừa gửi khiếu nại gần đây. Vui lòng đợi khoảng **{phut_con_lai} phút** nữa để gửi tiếp nhé!",
                parse_mode="Markdown"
            )
            return
        try:
            _ten = message.from_user.first_name or str(message.from_user.id)
            phong_web.ghi_nhan_khieu_nai(message.from_user.id, _ten, noi_dung)
        except Exception:
            pass

        LICH_SU_KHIEU_NAI[user_id] = now

        # Gửi báo cáo thẳng về Telegram của Sếp (ADMIN_ID)
        if ADMIN_ID != 0:
            bao_cao_admin = (
                "📩 **CÓ KHIẾU NẠI MỚI TỪ KHÁCH HÀNG**\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 **Người gửi:** {username} (ID: `{user_id}`)\n"
                f"🕒 **Thời gian:** {time.strftime('%H:%M:%S %d/%m/%Y')}\n"
                f"📄 **Nội dung:** {noi_dung}"
            )
            try:
                bot.send_message(ADMIN_ID, bao_cao_admin, parse_mode="Markdown")
            except Exception as e:
                print(f"Lỗi gửi khiếu nại cho Admin: {e}")

        bot.reply_to(
            message,
            "✅ **ĐÃ GHI NHẬN KHIẾU NẠI!**\n"
            "Phòng Pháp Chế đã chuyển trực tiếp hồ sơ của bạn lên Giám Đốc Điều Hành T02 xử lý. Xin cảm ơn!",
            parse_mode="Markdown"
        )

    # 5. LỆNH /giayphep
    elif lenh == "/giayphep":
        # Nếu Sếp gõ "/giayphep 123456789" -> Cấp giấy phép cho khách có ID đó
        target_id = user_id
        if user_id == ADMIN_ID and noi_dung.isdigit():
            target_id = int(noi_dung)

        license_key = tao_ma_giay_phep(target_id)
        msg = (
            "📜 **GIẤY PHÉP BẢN QUYỀN SỬ DỤNG - CHATBOT T02**\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"🆔 **Chủ sở hữu quyền dùng:** `{target_id}`\n"
            f"🔑 **Mã Giấy Phép (License Key):** `{license_key}`\n"
            f"📅 **Trạng thái:** Hiệu lực thương mại hợp pháp\n\n"
            "**QUY ĐỊNH BẢN QUYỀN:**\n"
            "✔️ **Được phép:** Sử dụng đầy đủ các tính năng hợp pháp của hệ thống Chatbot T02.\n"
            "❌ **Nghiêm cấm:** Sao chép mã nguồn, bán lại trái phép, dịch ngược hoặc phá hoại thuật toán mã hóa ma trận.\n"
            "⚖️ *Mọi hành vi bẻ khóa hoặc thương mại hóa trái phép mã giấy phép này đều vi phạm bản quyền và sẽ bị xử lý theo quy định.*"
        )
        bot.reply_to(message, msg, parse_mode="Markdown")
