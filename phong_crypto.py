import requests
import time
from datetime import datetime

SYMBOLS = ["BTC-USDT", "ETH-USDT", "SOL-USDT", "SUI-USDT", "DOGE-USDT"]
PHI_SAN = 0.001  # 0.1% moi chieu theo chuan OKX Spot
TAKE_PROFIT = 0.02  # Chot loi +2.0%
STOP_LOSS = -0.01   # Cat lo -1.0%

trang_thai_vi = {
    "so_du": 4.0000,
    "dang_giu": None,
    "gia_mua": 0.0,
    "so_luong": 0.0,
    "thang": 0,
    "tong_lenh": 0,
    "lich_su": []
}

def lay_du_lieu_okx(symbol):
    try:
        url = f"https://okx.com{symbol}&bar=5m&limit=15"
        res = requests.get(url, timeout=8).json()
        if res.get("code") == "0" and res.get("data"):
            candles = res["data"]
            gia_hien_tai = float(candles[0][4])
            gia_cu = float(candles[-1][4])
            bien_do = (gia_hien_tai - gia_cu) / gia_cu
            
            closes = [float(c[4]) for c in candles]
            trung_binh = sum(closes) / len(closes)
            do_lech = (gia_hien_tai - trung_binh) / trung_binh
            
            vector = round(max(0.0, min(1.0, 0.5 + bien_do * 25 + do_lech * 15)), 4)
            return gia_hien_tai, vector
    except Exception:
        pass
    return None, 0.0

def quet_ma_tran():
    ket_qua = []
    for sym in SYMBOLS:
        gia, vec = lay_du_lieu_okx(sym)
        if gia is not None:
            ket_qua.append((sym, gia, vec))
    ket_qua.sort(key=lambda x: x[2], reverse=True)
    return ket_qua

def xem_bao_cao_nhanh():
    ma_tran = quet_ma_tran()
    if not ma_tran:
        return "⚠️ Không thể kết nối dữ liệu OKX lúc này, vui lòng thử lại sau vài giây."
    
    gia_map = {sym: gia for sym, gia, _ in ma_tran}
    
    if trang_thai_vi["dang_giu"]:
        sym = trang_thai_vi["dang_giu"]
        gia_mua = trang_thai_vi["gia_mua"]
        gia_ht = gia_map.get(sym, gia_mua)
        gia_tri_ban = trang_thai_vi["so_luong"] * gia_ht * (1 - PHI_SAN)
        loi_lo_pct = ((gia_tri_ban - trang_thai_vi["so_du"]) / trang_thai_vi["so_du"]) * 100
        icon = "🟢" if loi_lo_pct >= 0 else "🔴"
        dong_trang_thai = (
            f"📌 Trạng thái: Đang giữ {sym} (mua: {gia_mua})\n"
            f"{icon} Tạm tính (sau phí): {loi_lo_pct:+.2f}% (~{gia_tri_ban:.4f} USDT)"
        )
    else:
        dong_trang_thai = "📌 Trạng thái: Đang cầm tiền mặt (chờ tín hiệu Vector >= 0.80)"

    dong_xep_hang = "\n".join([f"• {sym}: {gia} | Vector: {vec:.4f}" for sym, gia, vec in ma_tran])
    
    return (
        f"📊 MA TRẬN THỊ TRƯỜNG & VÍ ẢO (BẢN NÂNG CẤP)\n\n"
        f"💰 Vốn gốc chu kỳ: {trang_thai_vi['so_du']:.4f} USDT\n"
        f"{dong_trang_thai}\n"
        f"🏆 Thành tích: Thắng {trang_thai_vi['thang']}/{trang_thai_vi['tong_lenh']} lệnh\n"
        f"⚙️ Quy tắc: TP +2.0% | SL -1.0% | Phí sàn 0.1%/chiều\n\n"
        f"🔢 Xếp hạng Vector hiện tại:\n{dong_xep_hang}\n\n"
        f"📋 Gõ /lichsu để xem các lệnh đã chốt."
    )

def xem_lich_su():
    if not trang_thai_vi["lich_su"]:
        return "📭 Chưa có lệnh nào được đóng trong phiên chạy hiện tại."
    ds = "\n".join(trang_thai_vi["lich_su"][-5:])
    return f"📜 5 LỆNH ĐÓNG GẦN NHẤT:\n\n{ds}"

def chay_chu_ky_giao_dich():
    ma_tran = quet_ma_tran()
    if not ma_tran:
        return None
    
    gia_map = {sym: gia for sym, gia, _ in ma_tran}
    vec_map = {sym: vec for sym, _, vec in ma_tran}
    gio_vn = datetime.utcnow().strftime("%H:%M UTC")

    if trang_thai_vi["dang_giu"]:
        sym = trang_thai_vi["dang_giu"]
        gia_ht = gia_map.get(sym)
        if not gia_ht:
            return None
        
        gia_tri_ban = trang_thai_vi["so_luong"] * gia_ht * (1 - PHI_SAN)
        ty_le_loi_lo = (gia_tri_ban - trang_thai_vi["so_du"]) / trang_thai_vi["so_du"]
        vec_ht = vec_map.get(sym, 0.5)
        
        ly_do = None
        if ty_le_loi_lo >= TAKE_PROFIT:
            ly_do = "🎯 CHỐT LỜI (TP)"
        elif ty_le_loi_lo <= STOP_LOSS:
            ly_do = "🛡️ CẮT LỖ (SL)"
        elif vec_ht < 0.35:
            ly_do = "📉 ĐẢO CHIỀU VECTOR"
            
        if ly_do:
            von_cu = trang_thai_vi["so_du"]
            trang_thai_vi["so_du"] = round(gia_tri_ban, 4)
            trang_thai_vi["tong_lenh"] += 1
            if trang_thai_vi["so_du"] > von_cu:
                trang_thai_vi["thang"] += 1
            
            lai_rong = trang_thai_vi["so_du"] - von_cu
            dong_ls = f"• [{gio_vn}] {sym}: {lai_rong:+.4f} USDT ({ty_le_loi_lo*100:+.2f}%) - {ly_do}"
            trang_thai_vi["lich_su"].append(dong_ls)
            trang_thai_vi["dang_giu"] = None
            trang_thai_vi["gia_mua"] = 0.0
            trang_thai_vi["so_luong"] = 0.0
            
            return (
                f"🔔 KHỚP LỆNH BÁN - {ly_do}\n"
                f"• Cặp: {sym} | Giá bán: {gia_ht}\n"
                f"• Lãi/Lỗ ròng (đã trừ phí): {lai_rong:+.4f} USDT ({ty_le_loi_lo*100:+.2f}%)\n"
                f"• Số dư ví mới: {trang_thai_vi['so_du']:.4f} USDT"
            )
    else:
        top_sym, top_gia, top_vec = ma_tran[0]
        if top_vec >= 0.80:
            von_sau_phi_mua = trang_thai_vi["so_du"] * (1 - PHI_SAN)
            trang_thai_vi["dang_giu"] = top_sym
            trang_thai_vi["gia_mua"] = top_gia
            trang_thai_vi["so_luong"] = von_sau_phi_mua / top_gia
            return (
                f"🚀 TÍN HIỆU MUA MỚI (VECTOR {top_vec:.4f})\n"
                f"• Cặp: {top_sym} | Giá vào: {top_gia}\n"
                f"• Vốn vào (đã trừ 0.1% phí mua): {von_sau_phi_mua:.4f} USDT\n"
                f"• Mục tiêu: TP +2.0% | SL -1.0%"
            )
    return None
