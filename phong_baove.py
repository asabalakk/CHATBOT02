import os
from datetime import datetime

_dem_luot_ngay = {}
GIOI_HAN_MIEN_PHI_NGAY = 3

def kiem_tra_han_muc_khach(user_id, admin_id):
    if str(user_id) == str(admin_id):
        return True, ""
    hom_nay = datetime.now().strftime("%Y-%m-%d")
    key = (str(user_id), hom_nay)
    so_luot = _dem_luot_ngay.get(key, 0)
    if so_luot >= GIOI_HAN_MIEN_PHI_NGAY:
        tb = (
            f"⏳ **Bạn đã dùng hết {GIOI_HAN_MIEN_PHI_NGAY} lượt tạo miễn phí hôm nay!**\n"
            f"👉 Vui lòng quét mã QR thanh toán đơn hàng vừa tạo để nhận bản gốc 8K sắc nét, "
            f"hoặc quay lại vào ngày mai để tiếp tục trải nghiệm miễn phí nhé!"
        )
        return False, tb
    _dem_luot_ngay[key] = so_luot + 1
    return True, ""

def don_dep_file_tam(*duong_dan_files):
    for fpath in duong_dan_files:
        try:
            if fpath and isinstance(fpath, str) and os.path.exists(fpath):
                os.remove(fpath)
        except Exception:
            pass
