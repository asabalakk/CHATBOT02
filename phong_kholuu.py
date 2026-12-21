import os
from datetime import datetime

def tu_dong_luu_san_pham(bot, admin_id, user, loai_lenh, mo_ta, duong_dan_file, la_video=False):
    kho_id = os.environ.get("KHO_LUU_TRU_ID", "").strip() or str(admin_id).strip()
    if not kho_id:
        return
    try:
        ten_khach = getattr(user, "first_name", "Khách") or "Khách"
        uid = getattr(user, "id", 0)
        vai_tro = "👑 SẾP (ADMIN)" if str(uid) == str(admin_id) else f"👤 Khách: {ten_khach} (`{uid}`)"
        thoi_gian = datetime.now().strftime("%H:%M:%S - %d/%m/%Y")
        caption = (
            f"📦 **LƯU TỰ ĐỘNG VÀO KHO SẾP**\n"
            f"• Nguồn: {vai_tro}\n"
            f"• Lệnh: `/{loai_lenh}` | Lúc: `{thoi_gian}`\n"
            f"• Mô tả: _{mo_ta[:300]}_"
        )
        if os.path.exists(duong_dan_file):
            with open(duong_dan_file, "rb") as f:
                if la_video:
                    bot.send_video(kho_id, f, caption=caption, parse_mode="Markdown")
                else:
                    bot.send_document(kho_id, f, caption=caption, parse_mode="Markdown")
    except Exception as e:
        print("LOI_KHO_LUU_TU_DONG:", e)
