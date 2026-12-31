with open("phong_crypto.py", "r", encoding="utf-8") as f:
    txt = f.read()

# 1. Nang cap tin nhan luc MUA (co Thoi gian VN + So tien mua + Che do)
old_buy = 'gui_tin_nhom_tg(f"🟢 BOT KHỚP LỆNH MUA: {ts}\\n• Giá vào: {tgia}\\n• Chỉ số Vec: {tv:.3f} | RSI: {tr:.1f}")'
new_buy = '''_t_vn = datetime.now(timezone(timedelta(hours=7))).strftime("%H:%M:%S %d/%m/%Y")
                    _che_do = "💰 TIỀN THẬT" if trang_thai_vi.get("real_mode") else "🧪 MÔ PHỎNG"
                    _von_vao = float(trang_thai_vi.get("so_du", 4.0))
                    gui_tin_nhom_tg(f"🟢 BOT KHỚP LỆNH MUA ({_che_do})\\n• Thời gian: {_t_vn}\\n• Cặp coin: {ts}\\n• Giá mua: {tgia}\\n• Số tiền mua: {_von_vao:.2f}$\\n• Chỉ số: Vec {tv:.3f} | RSI {tr:.1f}")'''

assert old_buy in txt, "Khong tim thay doan gui tin MUA"
txt = txt.replace(old_buy, new_buy, 1)

# 2. Nang cap tin nhan luc BAN (co Thoi gian VN + Gia mua/ban + Dong THANG hoac LO bao nhieu)
old_sell = 'gui_tin_nhom_tg(f"🔴 BOT CHỐT LỆNH: {s}\\n• Giá bán: {ght}\\n• Lời/Lỗ: {lr:+.4f}$")'
new_sell = '''_t_ban = datetime.now(timezone(timedelta(hours=7))).strftime("%H:%M:%S %d/%m/%Y")
            _cd_ban = "💰 TIỀN THẬT" if trang_thai_vi.get("real_mode") else "🧪 MÔ PHỎNG"
            _kq_dong = f"✅ THẮNG: +{lr:.4f}$ (+{tl*100:.2f}%)" if lr > 0 else f"❌ LỖ: {lr:.4f}$ ({tl*100:.2f}%)"
            gui_tin_nhom_tg(f"🔴 BOT CHỐT LỆNH BÁN ({_cd_ban})\\n• Thời gian: {_t_ban}\\n• Cặp coin: {s}\\n• Giá mua -> bán: {gm} -> {ght}\\n• {_kq_dong}")'''

assert old_sell in txt, "Khong tim thay doan gui tin BAN"
txt = txt.replace(old_sell, new_sell)

with open("phong_crypto.py", "w", encoding="utf-8") as f:
    f.write(txt)
