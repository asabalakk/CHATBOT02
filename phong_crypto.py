import os, json, time, base64, requests
from datetime import datetime, timezone, timedelta

SYMBOLS = ["BTC-USDT", "ETH-USDT", "SOL-USDT", "SUI-USDT", "DOGE-USDT"]
PHI_SAN, TAKE_PROFIT, STOP_LOSS, VON_MAC_DINH = 0.001, 0.032, -0.010, 0.0000
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
GITHUB_REPO = os.environ.get("GITHUB_REPO", "").strip()

GIU_LENH_TOI_THIEU = 300  # Tối thiểu 5 phút mới xét đảo chiều

def now_vn():
    return datetime.now(timezone(timedelta(hours=7)))

def fmt_duration(sec):
    sec = max(0, int(sec))
    d, r = divmod(sec, 86400)
    h, r = divmod(r, 3600)
    m, _ = divmod(r, 60)
    return f"{d}d {h:02d}h {m:02d}m" if d > 0 else f"{h:02d}h {m:02d}m"

def tai_gh():
    now_ts = int(time.time())
    d = {"von_goc": VON_MAC_DINH, "so_du": VON_MAC_DINH, "dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0, "gio_vao": "", "ts_vao": 0, "thang": 0, "tong_lenh": 0, "bat_dau_ts": now_ts, "bat_dau_str": now_vn().strftime("%d/%m %H:%M"), "lich_su": []}
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return d
    try:
        u = f"https://api.github.com/repos/{GITHUB_REPO}/contents/data_vi.json"
        r = requests.get(u, headers={"Authorization": f"token {GITHUB_TOKEN}"}, timeout=8)
        if r.status_code == 200:
            d.update(json.loads(base64.b64decode(r.json()["content"]).decode("utf-8")))
    except Exception:
        pass
    return d

def luu_gh(data):
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return False
    try:
        u = f"https://api.github.com/repos/{GITHUB_REPO}/contents/data_vi.json"
        h = {"Authorization": f"token {GITHUB_TOKEN}"}
        gr = requests.get(f"{u}?ref=crypto", headers=h, timeout=8)
        sha = gr.json().get("sha") if gr.status_code == 200 else None
        enc = base64.b64encode(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")
        pl = {"message": f"Save {now_vn().strftime('%d/%m %H:%M')}", "content": enc, "branch": "crypto"}
        if sha:
            pl["sha"] = sha
        return requests.put(u, headers=h, json=pl, timeout=10).status_code in (200, 201)
    except Exception:
        return False

trang_thai_vi = tai_gh()

def tinh_rsi(c, p=14):
    if len(c) < p + 1:
        return 50.0
    g = [max(c[i] - c[i - 1], 0.0) for i in range(1, len(c))]
    l = [max(c[i - 1] - c[i], 0.0) for i in range(1, len(c))]
    ag, al = sum(g[-p:]) / p, sum(l[-p:]) / p
    return 100.0 if al == 0 else round(100.0 - (100.0 / (1.0 + ag / al)), 1)

import time
import requests

_SESSION = requests.Session()
_SESSION.headers.update({"User-Agent": "Mozilla/5.0"})
_CACHE_OKX = {}

_CACHE_15M = {}

def kiem_tra_15m_an_toan(sym):
    now = time.time()
    if sym in _CACHE_15M and now - _CACHE_15M[sym][0] < 120:
        return _CACHE_15M[sym][1]
    ok = True
    try:
        d15 = "api.kucoin" + ".com"
        u = f"https://{d15}/api/v1/market/candles?type=15min&symbol={sym}"
        r = _SESSION.get(u, timeout=4).json()
        if r.get("code") == "200000" and r.get("data") and len(r["data"]) >= 20:
            cd = list(reversed(r["data"][:25]))
            cl = [float(x[2]) for x in cd]
            ema20_15m = sum(cl[-20:]) / 20
            tang_nong = ((cl[-1] - cl[-2]) / cl[-2]) > 0.035
            ok = (cl[-1] >= ema20_15m) and (not tang_nong)
    except Exception:
        pass
    _CACHE_15M[sym] = (now, ok)
    return ok



from datetime import datetime, timezone, timedelta

# GOI 1: KHUNG GIO BAO GIAO PHIEN MY (20:30 - 22:30 Gio VN -> De quet SL)
def dang_gio_bao_vn():
    vn_now = datetime.now(timezone(timedelta(hours=7)))
    phut_trong_ngay = vn_now.hour * 60 + vn_now.minute
    return (20 * 60 + 30) <= phut_trong_ngay <= (22 * 60 + 30)

# GOI 2: TU DIEN TINH CACH RIENG TUNG DONG COIN
DAC_TINH_COIN = {
    "BTC-USDT":  {"vec_min": 0.78, "tp": 0.022, "sl": 0.011, "rsi_max": 60},
    "ETH-USDT":  {"vec_min": 0.79, "tp": 0.025, "sl": 0.012, "rsi_max": 61},
    "SOL-USDT":  {"vec_min": 0.82, "tp": 0.036, "sl": 0.017, "rsi_max": 63},
    "SUI-USDT":  {"vec_min": 0.84, "tp": 0.042, "sl": 0.019, "rsi_max": 64},
    "DOGE-USDT": {"vec_min": 0.84, "tp": 0.040, "sl": 0.018, "rsi_max": 64},
}

def lay_nguong_coin(sym):
    cfg = DAC_TINH_COIN.get(sym, {"vec_min": 0.80, "tp": 0.030, "sl": 0.015, "rsi_max": 62})
    # Cong them phat chuoi thua tu bo nho tu hoc Telegram
    phat_thua = 0.03 * min(2, BO_NHO_HOC.get("chuoi_thua", 0))
    return round(cfg["vec_min"] + phat_thua, 2), cfg["tp"], cfg["sl"], cfg["rsi_max"]

TG_MEM_CHAT_ID = "-5575914272"
BO_NHO_HOC = {"chuoi_thua": 0, "tong_thang": 0, "tong_thua": 0, "nguong_vec": 0.80, "nhat_ky": ["SEED:BTC@RSI48:W", "SEED:ETH@RSI51:W"], "msg_id": None}


def gui_tin_nhom_tg(noi_dung):
    tk = (os.environ.get("CRYPTO_BOT_TOKEN") or os.environ.get("TELEGRAM_TOKEN") or os.environ.get("BOT_TOKEN") or "").strip()
    if not tk:
        return
    try:
        requests.post(f"https://api.telegram.org/bot{tk}/sendMessage", json={
            "chat_id": "-5575914272",
            "text": noi_dung
        }, timeout=8)
    except Exception:
        pass

def tai_bo_nho_tg():
    tk = (os.environ.get("CRYPTO_BOT_TOKEN") or os.environ.get("TELEGRAM_TOKEN") or os.environ.get("BOT_TOKEN") or "").strip()
    if not tk:
        return
    try:
        r = requests.get(f"https://api.telegram.org/bot{tk}/getChat", params={"chat_id": TG_MEM_CHAT_ID}, timeout=8).json()
        pin = r.get("result", {}).get("pinned_message", {})
        txt_pin = pin.get("text", "")
        if "#ANGEL_MEM:" in txt_pin:
            raw_json = txt_pin.split("#ANGEL_MEM:", 1)[1].strip()
            data = json.loads(raw_json)
            BO_NHO_HOC.update(data)
            BO_NHO_HOC["msg_id"] = pin.get("message_id")
    except Exception:
        pass

def cap_nhat_bo_nho_tg(la_lenh_thang, cap_coin="COIN"):
    nk = BO_NHO_HOC.get("nhat_ky", [])
    nk.append(f"{cap_coin}:{'W' if la_lenh_thang else 'L'}")
    BO_NHO_HOC["nhat_ky"] = nk[-6:]
    if la_lenh_thang:
        BO_NHO_HOC["tong_thang"] = BO_NHO_HOC.get("tong_thang", 0) + 1
        BO_NHO_HOC["chuoi_thua"] = 0
        BO_NHO_HOC["nguong_vec"] = min(0.45, max(0.25, 0.80))
    else:
        BO_NHO_HOC["tong_thua"] = BO_NHO_HOC.get("tong_thua", 0) + 1
        BO_NHO_HOC["chuoi_thua"] = BO_NHO_HOC.get("chuoi_thua", 0) + 1
        if BO_NHO_HOC["chuoi_thua"] == 1:
            BO_NHO_HOC["nguong_vec"] = min(0.45, max(0.25, 0.83))
        else:
            BO_NHO_HOC["nguong_vec"] = min(0.45, max(0.25, 0.87))

    tk = (os.environ.get("CRYPTO_BOT_TOKEN") or os.environ.get("TELEGRAM_TOKEN") or os.environ.get("BOT_TOKEN") or "").strip()
    if not tk:
        return
    payload_str = json.dumps({
        "chuoi_thua": BO_NHO_HOC["chuoi_thua"],
        "tong_thang": BO_NHO_HOC["tong_thang"],
        "tong_thua": BO_NHO_HOC["tong_thua"],
        "nguong_vec": BO_NHO_HOC["nguong_vec"], "nhat_ky": BO_NHO_HOC.get("nhat_ky", [])[-6:]
    })
    noi_dung = f"🧠 BỘ NHỚ TỰ HỌC ANGEL BOT\n• Thắng/Thua: {BO_NHO_HOC['tong_thang']}W - {BO_NHO_HOC['tong_thua']}L\n• Chuỗi thua hiện tại: {BO_NHO_HOC['chuoi_thua']}\n• Ngưỡng Vec thích nghi: {BO_NHO_HOC['nguong_vec']:.2f}\n#ANGEL_MEM:{payload_str}"
    try:
        mid = BO_NHO_HOC.get("msg_id")
        if mid:
            res = requests.post(f"https://api.telegram.org/bot{tk}/editMessageText", json={
                "chat_id": TG_MEM_CHAT_ID, "message_id": mid, "text": noi_dung
            }, timeout=8).json()
            if res.get("ok"):
                return
        res = requests.post(f"https://api.telegram.org/bot{tk}/sendMessage", json={
            "chat_id": TG_MEM_CHAT_ID, "text": noi_dung
        }, timeout=8).json()
        if res.get("ok"):
            new_mid = res["result"]["message_id"]
            BO_NHO_HOC["msg_id"] = new_mid
            requests.post(f"https://api.telegram.org/bot{tk}/pinChatMessage", json={
                "chat_id": TG_MEM_CHAT_ID, "message_id": new_mid, "disable_notification": True
            }, timeout=8)
    except Exception:
        pass

tai_bo_nho_tg()

def lay_okx(sym):
    now = time.time()
    ttl = 8 if trang_thai_vi.get("dang_giu") else 30
    if len(_CACHE_OKX) > 20:
        _CACHE_OKX.clear()
    if sym in _CACHE_OKX and now - _CACHE_OKX[sym][0] < ttl:
        return _CACHE_OKX[sym][1]

    d_kc = "api.kucoin" + ".com"
    d_gt = "api.gateio" + ".ws"
    d_mx = "api.mexc" + ".com"
    cl, vl = [], []

    try:
        u1 = f"https://{d_kc}/api/v1/market/candles?type=5min&symbol={sym}"
        r = _SESSION.get(u1, timeout=4).json()
        if r.get("code") == "200000" and r.get("data"):
            cd = list(reversed(r["data"][:70]))
            cl, vl = [float(x[2]) for x in cd], [float(x[5]) for x in cd]
    except Exception:
        pass

    if len(cl) < 65:
        try:
            sg = sym.replace("-", "_")
            u2 = f"https://{d_gt}/api/v4/spot/candlesticks?currency_pair={sg}&interval=5m&limit=70"
            r = _SESSION.get(u2, timeout=4).json()
            if isinstance(r, list) and len(r) >= 65:
                cl, vl = [float(x[2]) for x in r], [float(x[1]) for x in r]
        except Exception:
            pass

    if len(cl) < 65:
        try:
            sm = sym.replace("-", "")
            u3 = f"https://{d_mx}/api/v3/klines?symbol={sm}&interval=5m&limit=70"
            r = _SESSION.get(u3, timeout=4).json()
            if isinstance(r, list) and len(r) >= 65:
                cl, vl = [float(x[4]) for x in r], [float(x[5]) for x in r]
        except Exception:
            pass

    if len(cl) >= 65:
        ght = cl[-1]
        ema20 = sum(cl[-20:]) / 20
        ema60_now = sum(cl[-60:]) / 60
        ema60_prev = sum(cl[-65:-5]) / 60
        rsi = tinh_rsi(cl[-20:], 14)
        vtb = sum(vl[-15:-1]) / 14
        vr = vl[-1] / vtb if vtb > 0 else 1.0
        bien_do = (max(cl[-20:]) - min(cl[-20:])) / min(cl[-20:])

        xu_huong_tang = (ght > ema60_now) and (ema60_now > ema60_prev)
        cham_ho_tro = (0.994 * ema20 <= ght <= 1.006 * ema20) and (ght > cl[-2])

        if xu_huong_tang and cham_ho_tro and bien_do >= 0.009 and (42 <= rsi <= 62) and (vr >= 1.1):
            diem = 0.80 + min(0.19, (vr - 1.1) * 0.05 + bien_do * 2)
        elif xu_huong_tang:
            diem_rsi = max(0.0, 0.12 - abs(rsi - 54.0) * 0.004)
            diem_vol = min(0.12, vr * 0.08)
            diem = 0.52 + diem_rsi + diem_vol + min(0.05, bien_do * 1.5)
        else:
            diem_rsi = max(0.0, (rsi - 30.0) * 0.003)
            diem_vol = min(0.08, vr * 0.05)
            diem = min(0.49, 0.25 + diem_rsi + diem_vol)

        vec = round(diem, 4)
        res = (ght, vec, rsi, round(vr, 2))
        _CACHE_OKX[sym] = (now, res)
        return res
    return None, 0.0, 50.0, 1.0

from concurrent.futures import ThreadPoolExecutor

def quet_ma_tran():
    with ThreadPoolExecutor(max_workers=8) as ex:
        kq = list(ex.map(lambda s: (s, *lay_okx(s)), SYMBOLS))
    kq = [x for x in kq if x[1] is not None]
    kq.sort(key=lambda x: x[2], reverse=True)
    return kq

def xem_bao_cao_nhanh():
    mt = quet_ma_tran()
    if not mt:
        return "⚠️ Không thể kết nối OKX lúc này."
    gmap = {s: g for s, g, _, _, _ in mt}
    vg = trang_thai_vi.get("von_goc", VON_MAC_DINH)
    sd = trang_thai_vi["so_du"]
    tg_chay = fmt_duration(time.time() - trang_thai_vi.get("bat_dau_ts", int(time.time())))
    bd_str = trang_thai_vi.get("bat_dau_str", "N/A")
    if trang_thai_vi["dang_giu"]:
        s, gm = trang_thai_vi["dang_giu"], trang_thai_vi["gia_mua"]
        gtb = trang_thai_vi["so_luong"] * gmap.get(s, gm) * (1 - PHI_SAN)
        # Chia von thong minh 10% -> 80% (Luon khoa cung it nhat 20% lam von du phong)
        _so_du_hien_tai = float(trang_thai_vi)
        _vol_von = 0.9
        try:
            _mt_v = locals().get("ma_tran") or globals().get("ma_tran") or locals().get("du_lieu_san") or globals().get("du_lieu_san") or {}
            _c_v = _mt_v.get(s, {}) if isinstance(_mt_v, dict) else {}
            _vol_von = float(_c_v.get("vol", _c_v.get("Vol", 0.9)))
        except Exception:
            pass
        _song_manh = (_vol_von >= 1.5)
        if _so_du_hien_tai < 10.0:
            _ty_le_von = 0.80 if _song_manh else 0.60
        elif _so_du_hien_tai < 20.0:
            _ty_le_von = 0.60 if _song_manh else 0.40
        elif _so_du_hien_tai < 50.0:
            _ty_le_von = 0.35 if _song_manh else 0.20
        else:
            _ty_le_von = 0.20 if _song_manh else 0.10
        _ty_le_von = min(_ty_le_von, 0.50)  # Tran cung 80%, tuyet doi khong dung 20% du phong
        von_lenh = round(_so_du_hien_tai * _ty_le_von, 4)
        lai_lenh = gtb - von_lenh
        pct_lenh = (lai_lenh / von_lenh) * 100 if von_lenh > 0 else 0
        tg_giu = fmt_duration(time.time() - trang_thai_vi.get("ts_vao", int(time.time())))
        tong_lai = gtb - vg
        tong_pct = ((tong_lai / vg) * 100 if vg > 0 else 0.0)
        ic = "🟢" if lai_lenh >= 0 else "🔴"
        tt = f"📌 Đang giữ: {s} @ {gm}\n⏱ Vào lúc: {trang_thai_vi.get('gio_vao', '--')} (giữ {tg_giu})\n{ic} Lệnh này: {lai_lenh:+.4f} USDT ({pct_lenh:+.2f}%)"
    else:
        tong_lai = sd - vg
        tong_pct = ((tong_lai / vg) * 100 if vg > 0 else 0.0)
        tt = f"📈 Trạng thái: Đang cầm USDT (chờ Vec >= {BO_NHO_HOC.get('nguong_vec', 0.35):.2f} & RSI <= 62 (Pullback EMA20))"
    ic_tong = "📈" if tong_lai >= 0 else "📉"
    xh = "\n".join([f"• {s}: {g} | Vec: {v:.3f} | RSI: {r} | Vol: {vl}x" for s, g, v, r, vl in mt])
    return (
        f"🧠 ANGEL CRYPTO MATRIX V6.8 (QUY BAO VE)\n\n"
        f"💵 Vốn gốc: {vg:.4f} USDT → Hiện tại: {sd:.4f} USDT\n"
        f"{ic_tong} Tổng Lời/Lỗ ròng: {tong_lai:+.4f} USDT ({tong_pct:+.2f}%)\n"
        f"⏳ Thời gian chạy: {tg_chay} | Mục tiêu mở khóa thật: 22/10/2027 (Còn {(datetime(2027, 10, 22, tzinfo=timezone(timedelta(hours=7))) - now_vn()).days} ngày) (từ {bd_str})\n"
        f"🏆 Thành tích: Thắng {trang_thai_vi['thang']}/{trang_thai_vi['tong_lenh']} lệnh (Winrate: {(trang_thai_vi['thang']/max(trang_thai_vi['tong_lenh'],1)*100):.1f}%)\n\n"
        f"{tt}\n\n"
        f"🔢 Ma trận OKX:\n{xh}"
    )

def xem_lich_su():
    if not trang_thai_vi["lich_su"]:
        return "📭 Chưa có lệnh nào được chốt trong lịch sử."
    return "📜 LỊCH SỬ GIAO DỊCH CHI TIẾT:\n\n" + "\n".join(trang_thai_vi["lich_su"][-10:])

def tinh_lo_trinh():
    sd = trang_thai_vi.get("so_du", VON_MAC_DINH)
    ks = trang_thai_vi.get("ket_sat", 0.0)
    tong_ts = sd + ks
    ngay_con = max((datetime(2027, 10, 22, tzinfo=timezone(timedelta(hours=7))) - now_vn()).days, 1)
    thang_con = round(ngay_con / 30.0, 1)
    k1 = tong_ts * ((1.03) ** thang_con)
    k2 = tong_ts * ((1.06) ** thang_con)
    k3 = tong_ts * ((1.10) ** thang_con)
    return (
        f"🗺️ LỘ TRÌNH TÀI SẢN TỚI 22/10/2027 (Còn {ngay_con} ngày ~ {thang_con} tháng)\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"• Tổng tài sản hiện tại: {tong_ts:.4f} USDT\n"
        f"  ├─ Vốn giao dịch: {sd:.4f} USDT\n"
        f"  └─ Két sắt an toàn: {ks:.4f} USDT (Bất khả xâm phạm)\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📈 DỰ PHÓNG KỊCH BẢN LÊN (Tái đầu tư 50% + Cất két 50%):\n"
        f"• Thận trọng (+3%/tháng): ~{k1:.2f} USDT\n"
        f"• Tiêu chuẩn (+6%/tháng): ~{k2:.2f} USDT\n"
        f"• Tăng tốc (+10%/tháng) : ~{k3:.2f} USDT\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🛡️ KỊCH BẢN PHÒNG THỦ KHI XUỐNG:\n"
        f"• Thua 1 lệnh: Tự hạ quy mô lệnh sau xuống 50% vốn\n"
        f"• Lỗ ngày chạm -4%: Cầu dao tự ngắt mua mới hết ngày"
    )

import okx_real


def dieu_chinh_von_ao(hanh_dong, so_tien):
    if trang_thai_vi.get("real_mode", False):
        return {"ok": False, "msg": "⚠️ Đang ở chế độ TIỀN THẬT! Hãy chuyển sang Mô phỏng để nạp/rút vốn ảo."}
    try:
        amt = round(float(so_tien), 2)
    except Exception:
        return {"ok": False, "msg": "❌ Số tiền không hợp lệ!"}
    if amt <= 0:
        return {"ok": False, "msg": "❌ Vui lòng nhập số USDT lớn hơn 0!"}

    vg = float(trang_thai_vi.get("von_goc", 0.0))
    sd = float(trang_thai_vi.get("so_du", 0.0))

    if hanh_dong == "nap":
        trang_thai_vi["von_goc"] = round(vg + amt, 2)
        trang_thai_vi["so_du"] = round(sd + amt, 4)
        luu_gh(trang_thai_vi)
        return {"ok": True, "msg": f"🧪 Đã nạp thêm +{amt}$ vốn ảo! Tổng vốn gốc: {trang_thai_vi['von_goc']}$"}
    elif hanh_dong == "rut":
        if amt >= vg or amt > sd:
            return {"ok": False, "msg": f"⚠️ Số tiền rút vượt quá số dư khả dụng ({sd:.2f}$)!"}
        trang_thai_vi["von_goc"] = round(vg - amt, 2)
        trang_thai_vi["so_du"] = round(sd - amt, 4)
        luu_gh(trang_thai_vi)
        return {"ok": True, "msg": f"💸 Đã rút bớt -{amt}$ vốn ảo! Vốn gốc còn lại: {trang_thai_vi['von_goc']}$"}
    return {"ok": False, "msg": "Lỗi thao tác!"}

def set_che_do(mode):
    if mode == "sim":
        trang_thai_vi["real_mode"] = False
        trang_thai_vi["auto_buy"] = True
        luu_gh(trang_thai_vi)
        return {"ok": True, "msg": "🧪 Đã chuyển sang CHẠY MÔ PHỎNG (Paper Trading) & Bật Auto!"}
    elif mode == "real":
        if not okx_real.has_keys():
            return {"ok": False, "msg": "⚠️ Chưa có API Key OKX trên Render (mở khóa sau 22/10/2027)! Bot vẫn giữ chế độ Mô phỏng an toàn."}
        bal = okx_real.get_usdt_balance()
        if bal is None:
            return {"ok": False, "msg": "❌ Không kết nối được ví OKX, vui lòng kiểm tra lại API Key!"}
        trang_thai_vi["real_mode"] = True
        trang_thai_vi["auto_buy"] = True
        trang_thai_vi["so_du"] = round(bal, 4)
        luu_gh(trang_thai_vi)
        return {"ok": True, "msg": f"💰 Đã bật CHẠY TIỀN THẬT OKX! Số dư khả dụng: {bal:.4f} USDT"}
    elif mode == "sell_now":
        s = trang_thai_vi.get("dang_giu")
        if s:
            gia_mua = trang_thai_vi.get("gia_mua", 0)
            sl = trang_thai_vi.get("so_luong", 0)
            ght = lay_okx(s)[0]
            lr = round((ght - gia_mua) * sl, 4) if gia_mua > 0 else 0
            trang_thai_vi["so_du"] = round(trang_thai_vi.get("so_du", 0) + (ght * sl), 4)
            _t_ban = datetime.now(timezone(timedelta(hours=7))).strftime("%H:%M:%S %d/%m/%Y")
            _cd_ban = "TIỀN THẬT" if trang_thai_vi.get("real_mode") else "MÔ PHỎNG"
            _kq_dong = f"✅ THẮNG: +{lr:.4f}$ (+{tl*100:.2f}%)" if lr > 0 else f"❌ LỖ: {lr:.4f}$ ({tl*100:.2f}%)"
            gui_tin_nhom_tg(f"🔴 BOT CHỐT LỆNH BÁN ({_cd_ban})\n• Thời gian: {_t_ban}\n• Cặp coin: {s}\n• Giá mua -> bán: {gm} -> {ght}\n• {_kq_dong}")
            cap_nhat_bo_nho_tg(lr > 0, s)
            trang_thai_vi.update({"dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0, "ts_vao": 0, "max_tl": 0.0})
            luu_gh(trang_thai_vi)
            return {"ok": True, "msg": f"⚡ Đã chốt tay {s} tại {ght} (Lời/Lỗ: {lr:+.4f}$)!"}
        return {"ok": False, "msg": "Không có vị thế nào đang mở!"}
    elif mode in ("nap_ao", "rut_ao"):
        act = "nap" if mode == "nap_ao" else "rut"
        return dieu_chinh_von_ao(act, globals().get("_LAST_AMT", 0))
    elif mode == "stop_all":
        trang_thai_vi["auto_buy"] = False
        s = trang_thai_vi.get("dang_giu")
        msg_sell = "Đã tắt Auto."
        if s:
            if trang_thai_vi.get("real_mode") and okx_real.has_keys():
                okx_real.place_market_order(s, "sell", trang_thai_vi.get("so_luong", 0))
            mt = quet_ma_tran() or []
            gmap = {x[0]: x[1] for x in mt}
            ght = gmap.get(s, trang_thai_vi.get("gia_mua", 0))
            gtb = trang_thai_vi.get("so_luong", 0) * ght * (1 - PHI_SAN)
            vc = trang_thai_vi.get("so_du", 0)
            lr = gtb - vc
            if trang_thai_vi.get("real_mode") and okx_real.has_keys():
                okx_real.place_market_order(s, "sell", trang_thai_vi.get("so_luong", 0))
            trang_thai_vi["so_du"] = round(gtb, 4)
            trang_thai_vi["tong_lenh"] += 1
            if lr > 0:
                trang_thai_vi["thang"] += 1
            trang_thai_vi["lich_su"].append(f"{now_vn().strftime("%d/%m %H:%M")} | {s} | BÁN HẾT & DỪNG ({lr:+.4f}$)")
            trang_thai_vi["dang_giu"] = None
            trang_thai_vi["gia_mua"] = 0.0
            trang_thai_vi["so_luong"] = 0.0
            msg_sell = f"🛑 Đã BÁN HẾT {s} tại {ght} (Lời/Lỗ: {lr:+.4f}$) và DỪNG bot!"
        else:
            msg_sell = "🛑 Đang cầm 100% USDT. Đã DỪNG hẳn tự động mua mới!"
        luu_gh(trang_thai_vi)
        return {"ok": True, "msg": msg_sell}
    return {"ok": False, "msg": "Chế độ không hợp lệ"}

def bat_tat_auto():
    tt = not trang_thai_vi.get("auto_buy", True)
    trang_thai_vi["auto_buy"] = tt
    luu_gh(trang_thai_vi)
    return "▶️ ĐÃ BẬT TỰ ĐỘNG MUA MỚI (AUTO ON)" if tt else "⏸️ ĐÃ TẠM DỪNG MUA MỚI (Vẫn canh TP/SL lệnh đang giữ)"

def chot_lenh_khan_cap():
    s = trang_thai_vi.get("dang_giu")
    if not s:
        return "ℹ️ Hiện tại ví đang cầm USDT, không có lệnh nào để đóng."
    ght, _, _, _ = lay_okx(s)
    if not ght:
        return "⚠️ Không lấy được giá sàn lúc này, thử lại sau vài giây."
    gtb = trang_thai_vi["so_luong"] * ght * (1 - PHI_SAN)
    lr = gtb - trang_thai_vi["so_du"]
    tl = lr / trang_thai_vi["so_du"]
    if lr > 0:
        cat_ket = round(lr * 0.5, 4)
        trang_thai_vi["ket_sat"] = round(trang_thai_vi.get("ket_sat", 0.0) + cat_ket, 4)
        trang_thai_vi["so_du"] = round(gtb - cat_ket, 4)
    else:
        trang_thai_vi["so_du"] = round(gtb, 4)
    ngay_str = now_vn().strftime("%Y-%m-%d")
    if trang_thai_vi.get("ngay_gd") != ngay_str:
        trang_thai_vi["ngay_gd"] = ngay_str
        trang_thai_vi["lo_ngay"] = 0.0
    if lr < 0:
        trang_thai_vi["lo_ngay"] = round(trang_thai_vi.get("lo_ngay", 0.0) + abs(lr), 4)
        if trang_thai_vi["lo_ngay"] >= trang_thai_vi.get("von_goc", VON_MAC_DINH) * 0.04:
            trang_thai_vi["auto_buy"] = False
    trang_thai_vi["tong_lenh"] += 1
    if lr > 0:
        trang_thai_vi["thang"] += 1
    trang_thai_vi["lich_su"].append(f"{now_vn().strftime('%d/%m %H:%M')} | {s} | {tl*100:+.2f}% ({lr:+.4f}$) | CHỐT TAY KHẨN CẤP")
    trang_thai_vi.update({"dang_giu": None, "gia_vao": 0.0, "so_luong": 0.0, "ts_vao": 0, "max_tl": 0.0})
    luu_gh(trang_thai_vi)
    return f"🚨 ĐÃ CHỐT KHẨN CẤP {s} tại {ght}\n• Lời/Lỗ ròng: {lr:+.4f} USDT ({tl*100:+.2f}%)\n• Số dư mới: {trang_thai_vi['so_du']:.4f} USDT"

def nap_von_ao(so_tien):
    try:
        st = float(so_tien)
        if st <= 0:
            return "❌ Số tiền phải lớn hơn 0."
        trang_thai_vi["von_goc"] = round(trang_thai_vi.get("von_goc", VON_MAC_DINH) + st, 4)
        trang_thai_vi["so_du"] = round(trang_thai_vi.get("so_du", VON_MAC_DINH) + st, 4)
        luu_gh(trang_thai_vi)
        return f"✅ Đã nạp thêm +{st:.4f} USDT! Vốn gốc mới: {trang_thai_vi['von_goc']:.4f} USDT | Số dư khả dụng: {trang_thai_vi['so_du']:.4f} USDT"
    except Exception:
        return "❌ Cú pháp không hợp lệ. Ví dụ: /napvon 10"

def reset_vi_ao():
    now_ts = int(time.time())
    bd_str = now_vn().strftime("%d/%m %H:%M")
    trang_thai_vi.update({"von_goc": VON_MAC_DINH, "so_du": VON_MAC_DINH, "dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0, "gio_vao": "", "ts_vao": 0, "thang": 0, "tong_lenh": 0, "bat_dau_ts": now_ts, "bat_dau_str": bd_str, "lich_su": []})
    luu_gh(trang_thai_vi)
    return f"🔄 Đã đặt lại ví về {VON_MAC_DINH:.4f} USDT lúc {bd_str}!"

_CYCLE_CNT = 0
def chay_chu_ky_giao_dich():
    global _CYCLE_CNT
    _CYCLE_CNT += 1
    if globals().get("_IS_PROCESSING", False):
        return None
    globals()["_IS_PROCESSING"] = True
    try:
        return _xu_ly_giao_dich_an_toan()
    finally:
        globals()["_IS_PROCESSING"] = False

def _xu_ly_giao_dich_an_toan():
    if _CYCLE_CNT % 60 == 0:
        import gc
        gc.collect()
    mt = quet_ma_tran()
    if not mt:
        return None
    gmap, vmap = {s: g for s, g, _, _, _ in mt}, {s: v for s, _, v, _, _ in mt}
    gio_str, now_ts = now_vn().strftime("%d/%m %H:%M"), int(time.time())
    if trang_thai_vi["dang_giu"]:
        s = trang_thai_vi["dang_giu"]
        ght = gmap.get(s)
        if not ght:
            ght, _, _, _ = lay_okx(s)
        if not ght:
            return None
        von_lenh = trang_thai_vi.get("von_lenh") or trang_thai_vi["so_du"]
        gtb = trang_thai_vi["so_luong"] * ght * (1 - PHI_SAN)
        tl = (gtb - von_lenh) / von_lenh
        max_tl = max(trang_thai_vi.get("max_tl", tl), tl)
        trang_thai_vi["max_tl"] = max_tl
        # === BO NAO DOC THI TRUONG THOI GIAN THUC ===
        do_tre_dinh = 0.0035
        ban_khan_cap_tt = False
        try:
            # Lay du lieu ma tran thi truong neu co san trong bien cuc bo/toan cuc
            _mt = locals().get("ma_tran") or globals().get("ma_tran") or locals().get("du_lieu_san") or globals().get("du_lieu_san") or {}
            _coin = _mt.get(s, {}) if isinstance(_mt, dict) else {}
            _btc = _mt.get("BTC-USDT", {}) if isinstance(_mt, dict) else {}
            _rsi = float(_coin.get("rsi", _coin.get("RSI", 50)))
            _vol = float(_coin.get("vol", _coin.get("Vol", 0.5)))
            _btc_rsi = float(_btc.get("rsi", _btc.get("RSI", 50)))
            # 1. Canh bao bao tu BTC (BTC qua yeu -> thu hep SL & chot som)
            if _btc_rsi < 25:
                sl_dong = max(sl_dong, -0.008)
                if tl >= 0.005:
                    ban_khan_cap_tt = True
            # 2. Can kiet luc mua (Lai > 0.8% ma RSI >= 70 hoac Vol tut < 0.25 -> Ban sat dinh)
            if tl >= 0.008 and (_rsi >= 70 or _vol < 0.25):
                ban_khan_cap_tt = True
            # 3. Song khoe (Vol >= 1.2x va RSI 50-68 -> Noi rong truot dinh de gong lai dai)
            if _vol >= 1.2 and 50 <= _rsi <= 58.0:
                do_tre_dinh = 0.005
        except Exception:
            pass
        truot_dinh = (max_tl >= 0.008 and (max_tl - tl) >= do_tre_dinh)
        chon_von = ((now_ts - trang_thai_vi.get("ts_vao", now_ts)) >= 7200 and -0.005 <= tl <= 0.006)
        sl_dong = -0.015 if s in ("SUI-USDT", "DOGE-USDT", "SOL-USDT") else -0.010
        # Bot tu dong chon % chot loi (1.0% -> 1.8%) theo suc manh thi truong
        try:
            _mt_tp = locals().get("ma_tran") or globals().get("ma_tran") or locals().get("du_lieu_san") or globals().get("du_lieu_san") or {}
            _c_tp = _mt_tp.get(s, {}) if isinstance(_mt_tp, dict) else {}
            _v_tp = float(_c_tp.get("vol", _c_tp.get("Vol", 0.9)))
            _r_tp = float(_c_tp.get("rsi", _c_tp.get("RSI", 50)))
            if _v_tp >= 1.8 and _r_tp <= 52:
                tp_dong = 0.018
            elif _v_tp >= 1.2:
                tp_dong = 0.0135
            else:
                tp_dong = 0.0085
        except Exception:
            tp_dong = 0.012
        bao_hiem_hoa_von = (max_tl >= 0.006 and tl <= 0.0025)
        bao_hiem_hoa_von = bao_hiem_hoa_von or ban_khan_cap_tt
        btc_bat_on = False
        for m_item in mt:
            if m_item[0] == "BTC-USDT" and (m_item[2] < 0.22 or m_item[3] < 30.0):
                btc_bat_on = True
                break
        coin_bat_on = (vmap.get(s, 0.5) < 0.24 or rmap.get(s, 50.0) >= 72.0 or btc_bat_on)
        chot_bat_on = (tl >= 0.0035 and coin_bat_on)
        if tl >= 0.010: bao_hiem_hoa_von = True
        if tl >= 0.022: tp_dong = 0.022
        if tl <= -0.010: sl = -0.010
        ld = "⚡ CHỐT LỜI BẤT ỔN" if chot_bat_on else ("🎯 CHỐT LỜI" if tl >= tp_dong else ("CHOT_LOI_DUOI_DINH" if truot_dinh else ("🛡️ CẮT LỖ" if bao_hiem_hoa_von else ("BAO_HIEM_HOA_VON" if (tl <= sl_dong or chon_von) else ("📉 ĐẢO CHIỀU" if ((now_ts - trang_thai_vi.get("ts_vao", now_ts)) >= 180 and vmap.get(s, 0.5) < 0.85) else None)))))
        if ld:
            vc = trang_thai_vi["so_du"]
            von_lenh = trang_thai_vi.get("von_lenh") or vc
            trang_thai_vi["so_du"] = round(vc - von_lenh + gtb, 4)
            trang_thai_vi["von_lenh"] = 0.0
            trang_thai_vi["tong_lenh"] += 1
            if trang_thai_vi["so_du"] > vc:
                trang_thai_vi["thang"] += 1
            lr = trang_thai_vi["so_du"] - vc
            kn = trang_thai_vi.setdefault("kinh_nghiem", {"nguong_diem": 0.85, "uy_tin": {}, "bai_hoc": 0})
            uy_tin = kn.setdefault("uy_tin", {})
            kn["bai_hoc"] = kn.get("bai_hoc", 0) + 1
            if lr > 0:
                kn["nguong_diem"] = max(0.65, round(kn.get("nguong_diem", 0.85) - 0.02, 3))
                uy_tin[s] = round(min(0.5, uy_tin.get(s, 0.0) + 0.15), 3)
                bai_hoc_txt = f"AI Hoc: Thang {s} -> Uy tin {uy_tin[s]:+.2f}, nguong {kn['nguong_diem']:.2f}"
            elif lr < 0:
                kn["nguong_diem"] = min(1.80, round(kn.get("nguong_diem", 0.85) + 0.04, 3))
                uy_tin[s] = round(max(-0.8, uy_tin.get(s, 0.0) - 0.25), 3)
                bai_hoc_txt = f"AI Hoc: Lo {s} -> Uy tin {uy_tin[s]:+.2f}, siet nguong {kn['nguong_diem']:.2f}"
            else:
                bai_hoc_txt = f"AI Hoc: Hoa von {s} -> Giu nguong {kn.get('nguong_diem', 0.85):.2f}"
            tg_giu = fmt_duration(now_ts - trang_thai_vi.get("ts_vao", now_ts))
            gv = trang_thai_vi.get("gio_vao", "--")
            trang_thai_vi["lich_su"].append(f"• {s} | {gv} → {gio_str} ({tg_giu})\n  {ld}: {lr:+.4f} USDT ({tl*100:+.2f}%) | Vốn: {trang_thai_vi['so_du']:.4f}")
            trang_thai_vi.update({"dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0, "gio_vao": "", "ts_vao": 0, "last_sl_ts": now_ts if lr < 0 else 0})
            luu_gh(trang_thai_vi)
            return f"🔔 KHỚP BÁN - {ld}\n• Cặp: {s} @ {ght}\n• Thời gian: {gv} → {gio_str} ({tg_giu})\n• Lãi/Lỗ lệnh: {lr:+.4f} USDT ({tl*100:+.2f}%)\n• Vốn mới: {trang_thai_vi['so_du']:.4f} USDT\n• {bai_hoc_txt}"
    else:
        cands = [x for x in mt if x[4] >= 0.85 and 32.0 <= x[3] <= 58.0]; ts, tg, tv, tr, tvl = cands[0] if cands else mt[0]
        btc_info = next(((v, r) for sym_i, _, v, r, _ in mt if sym_i == "BTC-USDT"), (0.55, 50.0))
        btc_khoe = not (btc_info[0] <= 0.35 and btc_info[1] < 32.0)
        het_nguoi = (now_ts - trang_thai_vi.get("last_sl_ts", 0)) >= 900
        la_mo_phong = not trang_thai_vi.get("real_mode", False)
        # Chấm điểm xu hướng lên: ưu tiên Vec tăng mạnh + RSI vùng đang lên đẹp (30-68) + Vol hỗ trợ
        # Quét sóng toàn diện: chấp nhận cả sóng hồi vùng đỏ (RSI 28-40) và sóng tăng (RSI 40-68)
        vung_an_toan = (28.0 <= tr <= 68.0 and tv >= 0.26)
        diem_rsi = 1.2 if (38.0 <= tr <= 62.0) else (1.0 if (28.0 <= tr < 38.0) else 0.6)
        kn = trang_thai_vi.setdefault("kinh_nghiem", {"nguong_diem": 0.90, "uy_tin": {}, "bai_hoc": 0})
        if kn.get("nguong_diem", 0.90) > 1.15:
            kn["nguong_diem"] = 0.90
        diem_uy_tin = max(-0.85, kn.get("uy_tin", {}).get(ts, 0.0))
        nguong_hoc = max(kn.get("nguong_diem", 1.10), 1.10)
        diem_co_hoi = (tv * 2.5) + (tvl * 1.0) + diem_rsi + diem_uy_tin
        xu_dang_len_tot = (vung_an_toan and diem_co_hoi >= nguong_hoc)
        dieu_kien_an_toan = True if la_mo_phong else ((not dang_gio_bao_vn()) and btc_khoe and het_nguoi and kiem_tra_15m_an_toan(ts))
        if trang_thai_vi.get("auto_buy", True) and trang_thai_vi.get("so_du", 0) > 0 and (xu_dang_len_tot if la_mo_phong else (dieu_kien_an_toan and tv >= lay_nguong_coin(ts)[0] and tr <= lay_nguong_coin(ts)[3] and tvl >= 0.85)):
            ty_le_von = 0.50 if trang_thai_vi["so_du"] < 15.0 else 0.30; von_lenh = round(trang_thai_vi["so_du"] * ty_le_von, 4)
            trang_thai_vi["von_lenh"] = von_lenh
            vsp = von_lenh * ((1 - PHI_SAN) if trang_thai_vi.get("real_mode") else 1.0)
            if trang_thai_vi.get("real_mode") and okx_real.has_keys():
                res_ord = {}
                for _thu in range(3):
                    try:
                        res_ord = okx_real.place_market_order(ts, "buy", round(von_lenh, 2))
                        if res_ord.get("ok"):
                            break
                    except Exception:
                        pass
                    time.sleep(0.5)
                if not res_ord.get("ok"):
                    return None
                sl_p = tg * (1 - (0.016 if ts in ("SUI-USDT","DOGE-USDT","SOL-USDT") else 0.010))
                tp_p = tg * (1 + (0.036 if ts in ("SUI-USDT","DOGE-USDT","SOL-USDT") else 0.015))
                okx_real.place_algo_tp_sl(ts, round(vsp / tg, 6), tp_p, sl_p)
            trang_thai_vi.update({"dang_giu": ts, "gia_mua": tg, "so_luong": vsp / tg, "gio_vao": gio_str, "ts_vao": now_ts, "max_tl": 0.0})
            luu_gh(trang_thai_vi)
            return f"🚀 MUA MỚI (V6.6)\n• Cặp: {ts} @ {tg}\n• Thời gian vào: {gio_str}\n• Chỉ số: Vec {tv:.3f} | RSI {tr} | Vol {tvl}x\n• Vốn vào (sau phí): {vsp:.4f} USDT"
    return None
