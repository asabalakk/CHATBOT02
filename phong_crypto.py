import os, json, base64, requests
from datetime import datetime, timezone, timedelta

SYMBOLS = ["BTC-USDT", "ETH-USDT", "SOL-USDT", "SUI-USDT", "DOGE-USDT"]
PHI_SAN = 0.001
TAKE_PROFIT = 0.022
STOP_LOSS = -0.011
VON_MAC_DINH = 4.0000

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
GITHUB_REPO = os.environ.get("GITHUB_REPO", "").strip()
FILE_PATH = "data_vi.json"

def gio_vn_hien_tai():
    vn_tz = timezone(timedelta(hours=7))
    return datetime.now(vn_tz).strftime("%d/%m %H:%M")

def tai_du_lieu_tu_github():
    mac_dinh = {"so_du": VON_MAC_DINH, "dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0, "thang": 0, "tong_lenh": 0, "lich_su": []}
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return mac_dinh
    try:
        url = f"https://github.com{GITHUB_REPO}/contents/{FILE_PATH}?ref=crypto"
        headers = {"Authorization": f"token {GITHUB_TOKEN}", "Accept": "application/vnd.github.v3+json"}
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            content = base64.b64decode(res.json()["content"]).decode("utf-8")
            mac_dinh.update(json.loads(content))
    except Exception as e:
        print(f"Loi tai data GitHub: {e}", flush=True)
    return mac_dinh

def luu_du_lieu_len_github(data):
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return False
    try:
        url = f"https://github.com{GITHUB_REPO}/contents/{FILE_PATH}"
        headers = {"Authorization": f"token {GITHUB_TOKEN}", "Accept": "application/vnd.github.v3+json"}
        sha = None
        get_res = requests.get(f"{url}?ref=crypto", headers=headers, timeout=8)
        if get_res.status_code == 200:
            sha = get_res.json().get("sha")
        encoded = base64.b64encode(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")
        payload = {"message": f"Auto save [{gio_vn_hien_tai()}]", "content": encoded, "branch": "crypto"}
        if sha:
            payload["sha"] = sha
        put_res = requests.put(url, headers=headers, json=payload, timeout=10)
        return put_res.status_code in (200, 201)
    except Exception as e:
        print(f"Loi luu data GitHub: {e}", flush=True)
        return False

trang_thai_vi = tai_du_lieu_tu_github()

def tinh_rsi(closes, period=14):
    if len(closes) < period + 1:
        return 50.0
    gains, losses = [], []
    for i in range(1, len(closes)):
        diff = closes[i] - closes[i - 1]
        gains.append(max(diff, 0.0))
        losses.append(max(-diff, 0.0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100.0 - (100.0 / (1.0 + rs)), 1)

def lay_du_lieu_okx(symbol):
    try:
        url = f"https://okx.com{symbol}&bar=5m&limit=20"
        res = requests.get(url, timeout=8).json()
        if res.get("code") == "0" and res.get("data"):
            candles = list(reversed(res["data"]))
            closes = [float(c[4]) for c in candles]
            vols = [float(c[5]) for c in candles]
            gia_ht = closes[-1]
            gia_cu = closes[-15]
            bien_do = (gia_ht - gia_cu) / gia_cu
            ema_ngan = sum(closes[-5:]) / 5
            ema_dai = sum(closes[-15:]) / 15
            xu_huong = (ema_ngan - ema_dai) / ema_dai
            vol_tb = sum(vols[:-1]) / max(len(vols) - 1, 1)
            vol_ratio = vols[-1] / vol_tb if vol_tb > 0 else 1.0
            diem_vol = min(0.15, max(-0.05, (vol_ratio - 1.0) * 0.08))
            rsi = tinh_rsi(closes, 14)
            phat_qua_mua = -0.25 if rsi > 72 else (0.05 if 45 <= rsi <= 65 else 0.0)
            vector = round(max(0.0, min(1.0, 0.5 + bien_do * 20 + xu_huong * 20 + diem_vol + phat_qua_mua)), 4)
            return gia_ht, vector, rsi, round(vol_ratio, 2)
    except Exception:
        pass
    return None, 0.0, 50.0, 1.0

def quet_ma_tran():
    ket_qua = []
    for sym in SYMBOLS:
        gia, vec, rsi, vol_r = lay_du_lieu_okx(sym)
        if gia is not None:
            ket_qua.append((sym, gia, vec, rsi, vol_r))
    ket_qua.sort(key=lambda x: x[2], reverse=True)
    return ket_qua

def xem_bao_cao_nhanh():
    ma_tran = quet_ma_tran()
    if not ma_tran:
        return "⚠️ Không thể kết nối dữ liệu OKX lúc này, thử lại sau vài giây."
    gia_map = {sym: gia for sym, gia, _, _, _ in ma_tran}
    che_do_luu = "☁️ Đã bật lưu vĩnh viễn GitHub" if (GITHUB_TOKEN and GITHUB_REPO) else "⚠️ Lưu tạm RAM (chưa điền GITHUB_TOKEN)"
    if trang_thai_vi["dang_giu"]:
        sym = trang_thai_vi["dang_giu"]
        gia_mua = trang_thai_vi["gia_mua"]
        gia_ht = gia_map.get(sym, gia_mua)
        gia_tri_ban = trang_thai_vi["so_luong"] * gia_ht * (1 - PHI_SAN)
        loi_lo_pct = ((gia_tri_ban - trang_thai_vi["so_du"]) / trang_thai_vi["so_du"]) * 100
        icon = "🟢" if loi_lo_pct >= 0 else "🔴"
        dong_tt = f"📌 Đang giữ: {sym} (giá vào: {gia_mua})\n{icon} Tạm tính (sau phí): {loi_lo_pct:+.2f}% (~{gia_tri_ban:.4f} USDT)"
    else:
        dong_tt = "📌 Trạng thái: Đang cầm USDT (chờ Vector >= 0.78 & RSI <= 72)"
    dong_xh = "\n".join([f"• {sym}: {gia} | Vec: {vec:.3f} | RSI: {rsi} | Vol: {vol_r}x" for sym, gia, vec, rsi, vol_r in ma_tran])
    return (
        f"🧠 ANGEL CRYPTO MATRIX V3 (VECTOR + RSI + VOLUME)\n\n"
        f"💰 Vốn tích lũy: {trang_thai_vi['so_du']:.4f} USDT\n"
        f"{dong_tt}\n"
        f"🏆 Thành tích: Thắng {trang_thai_vi['thang']}/{trang_thai_vi['tong_lenh']} lệnh\n"
        f"💾 Bộ nhớ: {che_do_luu}\n\n"
        f"🔢 Bảng phân tích đa chỉ báo:\n{dong_xh}\n\n"
        f"📋 Lệnh: /lichsu | /reset"
    )

def xem_lich_su():
    if not trang_thai_vi["lich_su"]:
        return "📭 Chưa có lệnh nào được chốt trong lịch sử."
    return "📜 10 LỆNH CHỐT GẦN NHẤT:\n\n" + "\n".join(trang_thai_vi["lich_su"][-10:])

def reset_vi_ao():
    trang_thai_vi.update({"so_du": VON_MAC_DINH, "dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0, "thang": 0, "tong_lenh": 0, "lich_su": []})
    luu_du_lieu_len_github(trang_thai_vi)
    return f"🔄 Đã đặt lại ví ảo về {VON_MAC_DINH:.4f} USDT!"

def chay_chu_ky_giao_dich():
    ma_tran = quet_ma_tran()
    if not ma_tran:
        return None
    gia_map = {sym: gia for sym, gia, _, _, _ in ma_tran}
    vec_map = {sym: vec for sym, _, vec, _, _ in ma_tran}
    gio = gio_vn_hien_tai()
    if trang_thai_vi["dang_giu"]:
        sym = trang_thai_vi["dang_giu"]
        gia_ht = gia_map.get(sym)
        if not gia_ht:
            return None
        gia_tri_ban = trang_thai_vi["so_luong"] * gia_ht * (1 - PHI_SAN)
        ty_le = (gia_tri_ban - trang_thai_vi["so_du"]) / trang_thai_vi["so_du"]
        vec_ht = vec_map.get(sym, 0.5)
        ly_do = None
        if ty_le >= TAKE_PROFIT:
            ly_do = "🎯 CHỐT LỜI (TP)"
        elif ty_le <= STOP_LOSS:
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
            trang_thai_vi["lich_su"].append(f"• [{gio}] {sym}: {lai_rong:+.4f} USDT ({ty_le*100:+.2f}%) - {ly_do}")
            trang_thai_vi.update({"dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0})
            luu_du_lieu_len_github(trang_thai_vi)
            return f"🔔 KHỚP LỆNH BÁN - {ly_do}\n• Cặp: {sym} | Giá bán: {gia_ht}\n• Lãi/Lỗ ròng: {lai_rong:+.4f} USDT ({ty_le*100:+.2f}%)\n• Vốn mới: {trang_thai_vi['so_du']:.4f} USDT"
    else:
        top_sym, top_gia, top_vec, top_rsi, top_vol = ma_tran[0]
        if top_vec >= 0.78 and top_rsi <= 72 and top_vol >= 0.9:
            von_sau_phi = trang_thai_vi["so_du"] * (1 - PHI_SAN)
            trang_thai_vi.update({"dang_giu": top_sym, "gia_mua": top_gia, "so_luong": von_sau_phi / top_gia})
            luu_du_lieu_len_github(trang_thai_vi)
            return f"🚀 TÍN HIỆU MUA MỚI (V3)\n• Cặp: {top_sym} | Giá vào: {top_gia}\n• Chỉ số: Vec {top_vec:.3f} | RSI {top_rsi} | Vol {top_vol}x\n• Vốn vào (sau phí): {von_sau_phi:.4f} USDT"
    return None
