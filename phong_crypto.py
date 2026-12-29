import os, json, base64, requests
from datetime import datetime, timezone, timedelta

SYMBOLS = ["BTC-USDT", "ETH-USDT", "SOL-USDT", "SUI-USDT", "DOGE-USDT"]
PHI_SAN, TAKE_PROFIT, STOP_LOSS, VON_MAC_DINH = 0.001, 0.022, -0.011, 4.0000
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
GITHUB_REPO = os.environ.get("GITHUB_REPO", "").strip()
GH_HOST, OKX_HOST = "https://github.com", "www.okx.com"

def gio_vn():
    return datetime.now(timezone(timedelta(hours=7))).strftime("%d/%m %H:%M")

def tai_gh():
    d = {"so_du": VON_MAC_DINH, "dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0, "thang": 0, "tong_lenh": 0, "lich_su": []}
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return d
    try:
        r = requests.get(f"https://{GH_HOST}/repos/{GITHUB_REPO}/contents/data_vi.json?ref=crypto", headers={"Authorization": f"token {GITHUB_TOKEN}"}, timeout=8)
        if r.status_code == 200:
            d.update(json.loads(base64.b64decode(r.json()["content"]).decode("utf-8")))
    except Exception:
        pass
    return d

def luu_gh(data):
    if not GITHUB_TOKEN or not GITHUB_REPO:
        return False
    try:
        u = f"https://{GH_HOST}/repos/{GITHUB_REPO}/contents/data_vi.json"
        h = {"Authorization": f"token {GITHUB_TOKEN}"}
        gr = requests.get(f"{u}?ref=crypto", headers=h, timeout=8)
        sha = gr.json().get("sha") if gr.status_code == 200 else None
        enc = base64.b64encode(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")
        pl = {"message": f"Save {gio_vn()}", "content": enc, "branch": "crypto"}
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

def lay_okx(sym):
    try:
        r = requests.get(f"https://{OKX_HOST}/api/v5/market/candles?instId={sym}&bar=5m&limit=20", timeout=8).json()
        if r.get("code") == "0" and r.get("data"):
            cd = list(reversed(r["data"]))
            cl, vl = [float(x[4]) for x in cd], [float(x[5]) for x in cd]
            ght, gcu = cl[-1], cl[-15]
            bd = (ght - gcu) / gcu
            xh = ((sum(cl[-5:]) / 5) - (sum(cl[-15:]) / 15)) / (sum(cl[-15:]) / 15)
            vtb = sum(vl[:-1]) / max(len(vl) - 1, 1)
            vr = vl[-1] / vtb if vtb > 0 else 1.0
            dv = min(0.15, max(-0.05, (vr - 1.0) * 0.08))
            rsi = tinh_rsi(cl, 14)
            phat = -0.25 if rsi > 72 else (0.05 if 45 <= rsi <= 65 else 0.0)
            vec = round(max(0.0, min(1.0, 0.5 + bd * 20 + xh * 20 + dv + phat)), 4)
            return ght, vec, rsi, round(vr, 2)
    except Exception:
        pass
    return None, 0.0, 50.0, 1.0

def quet_ma_tran():
    kq = [(s, *lay_okx(s)) for s in SYMBOLS]
    kq = [x for x in kq if x[1] is not None]
    kq.sort(key=lambda x: x[2], reverse=True)
    return kq

def xem_bao_cao_nhanh():
    mt = quet_ma_tran()
    if not mt:
        return "⚠️ Không thể kết nối OKX lúc này."
    gmap = {s: g for s, g, _, _, _ in mt}
    luu = "☁️ GitHub" if (GITHUB_TOKEN and GITHUB_REPO) else "⚠️ RAM tạm"
    if trang_thai_vi["dang_giu"]:
        s, gm = trang_thai_vi["dang_giu"], trang_thai_vi["gia_mua"]
        gtb = trang_thai_vi["so_luong"] * gmap.get(s, gm) * (1 - PHI_SAN)
        pct = ((gtb - trang_thai_vi["so_du"]) / trang_thai_vi["so_du"]) * 100
        tt = f"📌 Giữ: {s} (vào: {gm})\n{'🟢' if pct >= 0 else '🔴'} Tạm tính: {pct:+.2f}% (~{gtb:.4f} USDT)"
    else:
        tt = "📌 Trạng thái: Cầm USDT (chờ Vec >= 0.78 & RSI <= 72)"
    xh = "\n".join([f"• {s}: {g} | Vec: {v:.3f} | RSI: {r} | Vol: {vl}x" for s, g, v, r, vl in mt])
    return f"🧠 ANGEL CRYPTO MATRIX V3\n\n💰 Vốn: {trang_thai_vi['so_du']:.4f} USDT\n{tt}\n🏆 Thắng: {trang_thai_vi['thang']}/{trang_thai_vi['tong_lenh']} | Lưu: {luu}\n\n🔢 Ma trận OKX:\n{xh}"

def xem_lich_su():
    return "📜 10 LỆNH GẦN NHẤT:\n\n" + "\n".join(trang_thai_vi["lich_su"][-10:]) if trang_thai_vi["lich_su"] else "📭 Chưa có lệnh nào chốt."

def reset_vi_ao():
    trang_thai_vi.update({"so_du": VON_MAC_DINH, "dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0, "thang": 0, "tong_lenh": 0, "lich_su": []})
    luu_gh(trang_thai_vi)
    return f"🔄 Đã đặt lại ví về {VON_MAC_DINH:.4f} USDT!"

def chay_chu_ky_giao_dich():
    mt = quet_ma_tran()
    if not mt:
        return None
    gmap, vmap, gio = {s: g for s, g, _, _, _ in mt}, {s: v for s, _, v, _, _ in mt}, gio_vn()
    if trang_thai_vi["dang_giu"]:
        s = trang_thai_vi["dang_giu"]
        ght = gmap.get(s)
        if not ght:
            return None
        gtb = trang_thai_vi["so_luong"] * ght * (1 - PHI_SAN)
        tl = (gtb - trang_thai_vi["so_du"]) / trang_thai_vi["so_du"]
        ld = "🎯 CHỐT LỜI" if tl >= TAKE_PROFIT else ("🛡️ CẮT LỖ" if tl <= STOP_LOSS else ("📉 ĐẢO CHIỀU" if vmap.get(s, 0.5) < 0.35 else None))
        if ld:
            vc = trang_thai_vi["so_du"]
            trang_thai_vi["so_du"] = round(gtb, 4)
            trang_thai_vi["tong_lenh"] += 1
            if trang_thai_vi["so_du"] > vc:
                trang_thai_vi["thang"] += 1
            lr = trang_thai_vi["so_du"] - vc
            trang_thai_vi["lich_su"].append(f"• [{gio}] {s}: {lr:+.4f} USDT ({tl*100:+.2f}%) - {ld}")
            trang_thai_vi.update({"dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0})
            luu_gh(trang_thai_vi)
            return f"🔔 KHỚP BÁN - {ld}\n• {s} @ {ght}\n• Lãi/Lỗ: {lr:+.4f} USDT ({tl*100:+.2f}%)\n• Vốn mới: {trang_thai_vi['so_du']:.4f} USDT"
    else:
        ts, tg, tv, tr, tvl = mt[0]
        if tv >= 0.78 and tr <= 72 and tvl >= 0.9:
            vsp = trang_thai_vi["so_du"] * (1 - PHI_SAN)
            trang_thai_vi.update({"dang_giu": ts, "gia_mua": tg, "so_luong": vsp / tg})
            luu_gh(trang_thai_vi)
            return f"🚀 MUA MỚI (V3)\n• {ts} @ {tg}\n• Vec {tv:.3f} | RSI {tr} | Vol {tvl}x\n• Vốn: {vsp:.4f} USDT"
    return None
