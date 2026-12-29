import requests
import math
import json
import os
from datetime import datetime

FILE_VI = "vi_ao_4usd.json"
DANH_SACH_COIN = ["BTC-USDT", "ETH-USDT", "SOL-USDT", "DOGE-USDT", "SUI-USDT"]
VECTOR_MAU = [1.5, 2.5, 0.9]

def tai_du_lieu_vi():
    if not os.path.exists(FILE_VI):
        du_lieu_mac_dinh = {
            "so_du_usdt": 4.00,
            "dang_giu_coin": None,
            "gia_mua": 0.0,
            "so_luong_coin": 0.0,
            "tong_lenh": 0,
            "lenh_thang": 0
        }
        luu_du_lieu_vi(du_lieu_mac_dinh)
        return du_lieu_mac_dinh
    with open(FILE_VI, "r", encoding="utf-8") as f:
        return json.load(f)

def luu_du_lieu_vi(data):
    with open(FILE_VI, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def tinh_cosine_similarity(v1, v2):
    tich_vo_huong = sum(a * b for a, b in zip(v1, v2))
    do_dai_1 = math.sqrt(sum(a * a for a in v1))
    do_dai_2 = math.sqrt(sum(b * b for b in v2))
    if do_dai_1 == 0 or do_dai_2 == 0:
        return 0.0
    return tich_vo_huong / (do_dai_1 * do_dai_2)

def lay_ma_tran_thi_truong():
    ma_tran_ket_qua = []
    headers = {"User-Agent": "Mozilla/5.0"}
    for symbol in DANH_SACH_COIN:
        try:
            url = "https://www.okx.com/api/v5/market/candles?instId=" + symbol + "&bar=5m&limit=15"
            res = requests.get(url, headers=headers, timeout=5).json()
            if res.get("code") != "0":
                continue
            nen = res["data"][::-1]
            gia_dong = [float(x[4]) for x in nen]
            khoi_luong = [float(x[5]) for x in nen]
            gia_hien_tai = gia_dong[-1]
            gia_cao_nhat = float(nen[-1][2])
            gia_thap_nhat = float(nen[-1][3])
            bien_dong_gia = ((gia_hien_tai - gia_dong[-4]) / gia_dong[-4]) * 100
            kl_trung_binh = sum(khoi_luong[:-1]) / len(khoi_luong[:-1])
            dot_bien_kl = (khoi_luong[-1] / kl_trung_binh) if kl_trung_binh > 0 else 1.0
            bien_do = gia_cao_nhat - gia_thap_nhat
            vi_the_nen = ((gia_hien_tai - gia_thap_nhat) / bien_do) if bien_do > 0 else 0.5
            vector_coin = [round(bien_dong_gia, 3), round(dot_bien_kl, 3), round(vi_the_nen, 3)]
            diem_tuong_dong = tinh_cosine_similarity(vector_coin, VECTOR_MAU)
            ma_tran_ket_qua.append({
                "symbol": symbol,
                "gia": gia_hien_tai,
                "vector": vector_coin,
                "diem": round(diem_tuong_dong, 4)
            })
        except Exception:
            continue
    ma_tran_ket_qua.sort(key=lambda x: x["diem"], reverse=True)
    return ma_tran_ket_qua

def chay_chu_ky_giao_dich():
    vi = tai_du_lieu_vi()
    ma_tran = lay_ma_tran_thi_truong()
    if not ma_tran:
        return None
    thong_bao = None
    thoi_gian = datetime.now().strftime("%H:%M %d/%m")
    if vi["dang_giu_coin"]:
        coin_dang_giu = vi["dang_giu_coin"]
        du_lieu_coin = next((x for x in ma_tran if x["symbol"] == coin_dang_giu), None)
        if du_lieu_coin:
            gia_ht = du_lieu_coin["gia"]
            ty_le_lai = ((gia_ht - vi["gia_mua"]) / vi["gia_mua"]) * 100
            if ty_le_lai >= 2.5 or ty_le_lai <= -1.5:
                tien_thu_ve = (vi["so_luong_coin"] * gia_ht) * 0.999
                vi["so_du_usdt"] = round(tien_thu_ve, 4)
                vi["tong_lenh"] += 1
                if ty_le_lai > 0:
                    vi["lenh_thang"] += 1
                    trang_thai = "🟢 CHỐT LỜI"
                else:
                    trang_thai = "🔴 CẮT LỖ"
                vi["dang_giu_coin"] = None
                vi["gia_mua"] = 0.0
                vi["so_luong_coin"] = 0.0
                luu_du_lieu_vi(vi)
                thong_bao = (
                    f"{trang_thai} ({thoi_gian})\n"
                    f"• Cặp: {coin_dang_giu}\n"
                    f"• Giá bán: {gia_ht} USDT ({ty_le_lai:+.2f}%)\n"
                    f"• Số dư ví ảo: {vi['so_du_usdt']:.4f} USDT\n"
                    f"• Tỷ lệ thắng: {vi['lenh_thang']}/{vi['tong_lenh']} lệnh"
                )
    else:
        ung_vien = ma_tran[0]
        if ung_vien["diem"] >= 0.85 and ung_vien["vector"][0] > 0.3 and vi["so_du_usdt"] >= 1.0:
            gia_mua = ung_vien["gia"]
            so_luong = (vi["so_du_usdt"] * 0.999) / gia_mua
            vi["dang_giu_coin"] = ung_vien["symbol"]
            vi["gia_mua"] = gia_mua
            vi["so_luong_coin"] = so_luong
            luu_du_lieu_vi(vi)
            thong_bao = (
                f"🚀 KHỚP LỆNH MUA ẢO ({thoi_gian})\n"
                f"• Cặp: {ung_vien['symbol']}\n"
                f"• Giá vào: {gia_mua} USDT\n"
                f"• Vector: {ung_vien['vector']}\n"
                f"• Điểm Cosine: {ung_vien['diem']}\n"
                f"• Vốn vào lệnh: {vi['so_du_usdt']:.4f} USDT\n"
                f"⚠️ Dữ liệu mô phỏng toán học, không phải lời khuyên đầu tư."
            )
    return thong_bao

def xem_bao_cao_nhanh():
    vi = tai_du_lieu_vi()
    ma_tran = lay_ma_tran_thi_truong()
    dong_ma_tran = "\n".join([f"• {x['symbol']}: {x['gia']} | Vector: {x['diem']}" for x in ma_tran])
    trang_thai_giu = f"Đang giữ {vi['dang_giu_coin']} (giá {vi['gia_mua']})" if vi['dang_giu_coin'] else "Đang cầm tiền mặt (chờ tín hiệu)"
    return (
        f"📊 MA TRẬN THỊ TRƯỜNG & VÍ ẢO 4$\n\n"
        f"💰 Số dư ví ảo: {vi['so_du_usdt']:.4f} USDT\n"
        f"📌 Trạng thái: {trang_thai_giu}\n"
        f"🏆 Thành tích: Thắng {vi['lenh_thang']}/{vi['tong_lenh']} lệnh\n\n"
        f"🧮 Xếp hạng Vector hiện tại:\n{dong_ma_tran}\n\n"
        f"⚠️ Số liệu tính toán tự động để tham khảo, không phải lời khuyên đầu tư."
    )
