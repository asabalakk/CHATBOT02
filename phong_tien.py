import json
import os
import time
import random
import urllib.parse

FILE_DB = "so_ketoan.json"

# SẾP ĐIỀN THÔNG TIN NGÂN HÀNG CỦA SẾP VÀO 3 DÒNG DƯỚI ĐỂ TẠO QR TỰ ĐỘNG:
NGAN_HANG = "MB"                 # VD: MB, VCB, TCB, BIDV, ACB, TPB...
SO_TAI_KHOAN = "0909888999"      # Thay bằng số tài khoản thật của Sếp
TEN_CHU_TK = "ANGEL AI KING"     # Tên chủ tài khoản không dấu

BANG_GIA = {
    "taoanh": 10000,
    "banner": 20000,
    "danhthiep": 20000,
    "postcard": 15000
}

def tai_du_lieu():
    if os.path.exists(FILE_DB):
        try:
            with open(FILE_DB, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"don_hang": [], "tong_doanh_thu": 0}

def luu_du_lieu(data):
    with open(FILE_DB, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def tao_link_qr(so_tien, ma_don):
    noi_dung = urllib.parse.quote(f"THANH TOAN {ma_don}")
    ten = urllib.parse.quote(TEN_CHU_TK)
    return f"https://vietqr.io{NGAN_HANG}-{SO_TAI_KHOAN}-compact2.png?amount={so_tien}&addInfo={noi_dung}&accountName={ten}"

def tao_don_tu_dong(user_id, ten_khach, loai_dv, mo_ta, file_goc=""):
    data = tai_du_lieu()
    ma_don = f"AG{random.randint(1000, 9999)}"
    gia = BANG_GIA.get(loai_dv, 20000)
    don = {
        "ma": ma_don,
        "user_id": user_id,
        "khach": ten_khach,
        "dich_vu": loai_dv.upper(),
        "noi_dung": mo_ta[:60],
        "gia": gia,
        "file_goc": file_goc,
        "trang_thai": "CHO_THANH_TOAN",
        "thoi_gian": time.strftime("%d/%m/%Y %H:%M")
    }
    data["don_hang"].append(don)
    luu_du_lieu(data)
    return don

def xu_ly_tien(bot, message, admin_id):
    text = message.text.strip()
    parts = text.split()
    cmd = parts[0].lower().split("@")[0]
    data = tai_du_lieu()

    if cmd == "/duyet":
        if message.from_user.id != admin_id:
            return bot.reply_to(message, "⛔ Chỉ Sếp mới được duyệt đơn!")
        if len(parts) < 2:
            return bot.reply_to(message, "⚠️ Nhập mã đơn cần duyệt. VD: `/duyet AG1234`", parse_mode="Markdown")
        ma_can_duyet = parts[1].upper()
        for d in data["don_hang"]:
            if d["ma"] == ma_can_duyet:
                if d["trang_thai"] == "DA_THANH_TOAN":
                    return bot.reply_to(message, f"ℹ️ Đơn `{ma_can_duyet}` đã duyệt rồi.", parse_mode="Markdown")
                d["trang_thai"] = "DA_THANH_TOAN"
                data["tong_doanh_thu"] += d["gia"]
                luu_du_lieu(data)
                bot.reply_to(message, f"✅ Đã duyệt đơn `{ma_can_duyet}` (+{d['gia']:,}đ)!", parse_mode="Markdown")
                try:
                    bot.send_message(d["user_id"], f"🎉 Đơn hàng `{ma_can_duyet}` ({d['dich_vu']}) đã được Sếp duyệt thanh toán! Đang gửi bản gốc không watermark cho bạn...", parse_mode="Markdown")
                    if d.get("file_goc") and os.path.exists(d["file_goc"]):
                        with open(d["file_goc"], "rb") as doc:
                            bot.send_document(d["user_id"], doc, caption=f"💎 File gốc chất lượng cao - Đơn `{ma_can_duyet}`", parse_mode="Markdown")
                        os.remove(d["file_goc"])
                except Exception:
                    pass
                return
        return bot.reply_to(message, f"❌ Không tìm thấy mã đơn `{ma_can_duyet}`.", parse_mode="Markdown")

    if cmd == "/doanhthu":
        if message.from_user.id != admin_id:
            return bot.reply_to(message, "⛔ Chỉ Sếp mới được xem doanh thu!")
        tong_don = len(data["don_hang"])
        da_tt = sum(1 for d in data["don_hang"] if d["trang_thai"] == "DA_THANH_TOAN")
        kq = (
            f"📊 *BÁO CÁO KẾ TOÁN ANGEL V2*\n"
            f"• Doanh thu thực nhận: *{data['tong_doanh_thu']:,}đ*\n"
            f"• Tổng đơn: *{tong_don}* (✅ Đã thu: {da_tt} | ⏳ Chờ thu: {tong_don - da_tt})\n\n"
            f"📝 *5 đơn gần nhất:*\n"
        )
        for d in data["don_hang"][-5:][::-1]:
            icon = "✅" if d["trang_thai"] == "DA_THANH_TOAN" else "⏳"
            kq += f"{icon} `{d['ma']}` - {d['dich_vu']} - {d['gia']:,}đ ({d['khach']})\n"
        return bot.reply_to(message, kq, parse_mode="Markdown")

    don_cua_toi = [d for d in data["don_hang"] if d["user_id"] == message.from_user.id][-5:]
    if not don_cua_toi:
        return bot.reply_to(message, "📭 Bạn chưa có đơn hàng nào!", parse_mode="Markdown")
    msg = "🧾 *ĐƠN HÀNG CỦA BẠN:*\n"
    for d in don_cua_toi[::-1]:
        tt = "✅ Đã thanh toán" if d["trang_thai"] == "DA_THANH_TOAN" else "⏳ Chờ thanh toán"
        msg += f"• `{d['ma']}` | {d['dich_vu']} | *{d['gia']:,}đ* | {tt}\n"
    bot.reply_to(message, msg, parse_mode="Markdown")
