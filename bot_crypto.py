import os, time, threading, telebot
from telebot.types import BotCommand, ReplyKeyboardMarkup, KeyboardButton
from flask import Flask, redirect
import phong_crypto

BOT_TOKEN = os.environ.get("CRYPTO_BOT_TOKEN", "").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0").strip() or "0")
app = Flask(__name__)
import auth_lock
auth_lock.init_lock(app, lambda: globals().get("bot"))

GIU_LENH_TOI_THIEU = 300  # Tối thiểu 5 phút mới xét đảo chiều

def kb():
    m = ReplyKeyboardMarkup(resize_keyboard=True)
    m.row(KeyboardButton("📊 Báo cáo"), KeyboardButton("📜 Lịch sử"))
    m.row(KeyboardButton("⚡ Quét ngay"), KeyboardButton("🤖 Bật/Tắt Auto"), KeyboardButton("🚨 Chốt lệnh ngay"))
    m.row(KeyboardButton("📊 Lộ trình"), KeyboardButton("🔄 Reset ví"), KeyboardButton("🌐 Web Admin"))
    return m

@app.route("/")
def home():
    vi = phong_crypto.trang_thai_vi
    mt = phong_crypto.quet_ma_tran()
    gmap = {s: g for s, g, _, _, _ in mt}
    vg, sd = vi.get("von_goc", 0.0), vi["so_du"]
    tg_chay = phong_crypto.fmt_duration(time.time() - vi.get("bat_dau_ts", int(time.time())))
    if vi["dang_giu"]:
        s, gm = vi["dang_giu"], vi["gia_mua"]
        gia_ht = gmap.get(s)
        if not gia_ht:
            gia_ht, _, _, _ = phong_crypto.lay_okx(s)
        gia_ht = gia_ht or gm
        gtb = vi["so_luong"] * gia_ht * (1 - phong_crypto.PHI_SAN)
        vl = vi.get("von_lenh") or vg
        tong_lai = gtb - vl
        tl_pt = (tong_lai / vl * 100) if vl > 0 else 0.0
        mau_pnl = "#10b981" if tong_lai >= 0 else "#ef4444"
        dau_pnl = "+" if tong_lai >= 0 else ""
        tg_giu = phong_crypto.fmt_duration(time.time() - vi.get("ts_vao", int(time.time())))
        tt_str = f"{s} @ {gm} (từ {vi.get('gio_vao','--')} | giữ {tg_giu}) <span style='color:{mau_pnl};margin-left:6px;'>[{dau_pnl}{tong_lai:.4f}$ ({dau_pnl}{tl_pt:.2f}%)]</span>"
    else:
        tong_lai = sd - vg
        tt_str = "Đang cầm USDT (Chờ tín hiệu)"
    tong_pct = ((tong_lai / vg) * 100 if vg > 0 else 0.0)
    mau = "#22c55e" if tong_lai >= 0 else "#ef4444"
    rows = "".join([f"<tr><td>{s}</td><td>{g}</td><td>{v:.3f}</td><td>{r}</td><td>{vl}x</td></tr>" for s, g, v, r, vl in mt])
    ls = "<br><br>".join(vi["lich_su"][-10:]).replace("\n", "<br>") or "Chưa có lệnh nào chốt."
    u_ai = "https://hatbot02-gbnw." + "onrender.com"
    return (
        "<meta charset=utf-8><meta name=viewport content=width=device-width,initial-scale=1>"
        "<title>ANGEL CRYPTO ADMIN</title><style>"
        "body{background:#0b1120;color:#e2e8f0;font-family:sans-serif;padding:14px;margin:0}"
        ".grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px}"
        ".box{background:#162032;border:1px solid #1e293b;border-radius:10px;padding:12px}"
        ".lbl{font-size:11px;color:#94a3b8;text-transform:uppercase}.val{font-size:17px;font-weight:bold;margin-top:4px}"
        ".nav{display:flex;gap:8px;margin-bottom:14px;flex-wrap:wrap}"
        ".btn{background:#2563eb;color:#fff;padding:8px 12px;border-radius:8px;text-decoration:none;font-size:13px;font-weight:bold}"
        "table{width:100%;border-collapse:collapse;margin-top:6px}th,td{padding:8px 4px;border-bottom:1px solid #1e293b;text-align:left;font-size:13px}</style>"
        "<h3 style=margin:0 0 12px 0;color:#f59e0b>ANGEL CRYPTO <span style=background:#f59e0b;color:#000;padding:2px 6px;border-radius:4px;font-size:11px>ADMIN V6.8</span></h3>"
        f"<div class=nav><a class=btn href=/>🔄 Làm mới</a><a class=btn href={u_ai} target=_blank>📊 Web AI Admin</a><a class=btn style=background:#dc2626 href=/reset>🗑 Reset Ví</a><form action=/nap_von method=get style='display:inline-flex;gap:4px;margin-left:8px'><input type=number step=any name=so_tien placeholder='Thêm USDT...' required style='width:95px;padding:6px 8px;border-radius:6px;border:1px solid #334155;background:#0f172a;color:#fff;font-size:12px'><button type=submit style='padding:6px 10px;border-radius:6px;border:none;background:#10b981;color:#fff;font-weight:bold;cursor:pointer;font-size:12px'>➕ Nạp vốn</button></form></div>"
        f"<div class=grid><div class=box style=display:grid;grid-template-columns:1fr_1fr;gap:6px><div style=background:rgba(56,189,248,0.08);border:1px_solid_#0284c7;border-radius:8px;padding:6px><div class=lbl style=color:#38bdf8;font-size:10px>🧪 VÍ ẢO</div><div id=val_vi_ao class=val style=font-size:13px>{vg:.2f} → {sd:.4f}$</div></div><div style=background:rgba(16,185,129,0.08);border:1px_solid_#059669;border-radius:8px;padding:6px><div class=lbl style=color:#10b981;font-size:10px>💰 VÍ THẬT (0$)</div><div id=val_vi_thuc class=val style=font-size:13px>0.00 → {0.0:.4f}$</div></div></div>"
        f"<div class=box><div class=lbl>Tổng Lời / Lỗ Ròng</div><div id=val_tong_loi class=val style=color:{mau}>{tong_lai:+.4f}$ ({tong_pct:+.2f}%)</div></div>"
        f"<div class=box><div class=lbl>Thời Gian Chạy</div><div class=val style=font-size:14px>{tg_chay}</div><div style=font-size:11px;color:#64748b>Từ {vi.get('bat_dau_str','--')}</div></div>"
        f"<div class=box><div class=lbl>Tỷ Lệ Thắng</div><div class=val>{'{}/{}'.format(vi['thang'],vi['tong_lenh'])+' lệnh' if vi.get('real_mode') else '0/0 lệnh (Chỉ Tiền thật)'}</div></div></div>"
        f"<div class=box style=margin-bottom:12px><div class=lbl>Vị Thế Giao Dịch Hiện Tại</div><div style=margin-top:6px;font-size:14px;font-weight:bold>{tt_str}</div></div>"
        f"<div class=box style=margin-bottom:12px><div class=lbl>Ma Trận OKX (Thời gian thực • OKX Live)</div><table><tr><th>Cặp</th><th>Giá</th><th>Vec</th><th>RSI</th><th>Vol</th></tr>{rows}</table></div>"
        ""
    f"<div class=box><script>setInterval(function(){{try{{var boxes=document.querySelectorAll('.box'),posTxt='';boxes.forEach(function(b){{if(b.innerText.indexOf('VỊ THẾ GIAO DỊCH HIỆN TẠI')!==-1)posTxt=b.innerText;}});var ao=document.getElementById('val_vi_ao'),tl=document.getElementById('val_tong_loi');if(!ao)return;var vg=parseFloat(ao.innerText.split('->')[0]);if(isNaN(vg))vg=0.0;if(!posTxt||posTxt.indexOf('Đang cầm USDT')!==-1||posTxt.indexOf('-USDT')===-1||vg<=0){{ao.innerText=vg.toFixed(2)+' -> '+vg.toFixed(4)+'$';if(tl){{tl.style.color='#10b981';tl.innerText='+0.0000$ (+0.00%)';}}return;}}var idx=posTxt.indexOf('-USDT'),pair=posTxt.substring(0,idx+5).split(/\\s+/).pop(),m=posTxt.substring(idx+5).replace(/,/g,'').match(/([0-9]+\\.?[0-9]*)/);if(!m)return;var ep=parseFloat(m[1]),lp=0;document.querySelectorAll('tr').forEach(function(r){{var d=r.querySelectorAll('td');if(d.length>=2&&d[0].innerText.trim()===pair)lp=parseFloat(d[1].innerText.replace(/,/g,''));}});if(!lp||!ep)return;var eq=vg*(lp/ep),pnl=eq-vg;ao.innerText=vg.toFixed(2)+' -> '+eq.toFixed(4)+'$';if(tl){{tl.style.color=pnl>=0?'#10b981':'#ef4444';tl.innerText=(pnl>=0?'+':'')+pnl.toFixed(4)+'$ ('+(pnl>=0?'+':'')+((pnl/vg)*100).toFixed(2)+'%)';}}}}catch(e){{}}}},1200);</script><div class=lbl>Lịch Sử Thời Gian Giao Dịch</div><script>setInterval(function(){{try{{var boxes=document.querySelectorAll('.box');for(var i=0;i<boxes.length;i++){{var b=boxes[i];if(b.innerText&&b.innerText.indexOf('THỜI GIAN CHẠY')!==-1){{var divs=b.querySelectorAll('div');if(divs.length>=3){{var subTxt=divs[2].innerText||'';var idx=subTxt.indexOf('Từ ');if(idx!==-1){{var st=subTxt.slice(idx+3).trim();var pts=st.split(' ');if(pts.length>=2){{var dm=pts[0].split('/');var hm=pts[1].split(':');var now=new Date();var yr=now.getFullYear();if(Number(dm[1])===12&&now.getMonth()===0)yr--;var dt=new Date(yr,Number(dm[1])-1,Number(dm[0]),Number(hm[0]),Number(hm[1]),0);var tot=Math.max(0,Math.floor((Date.now()-dt.getTime())/1000));var h=String(Math.floor(tot/3600)).padStart(2,'0');var m=String(Math.floor((tot%3600)/60)).padStart(2,'0');var s=String(tot%60).padStart(2,'0');divs[1].innerText=h+'h '+m+'m '+s+'s';}}}}}}}}}}}}catch(e){{}}}},1000);</script><div style=margin-top:8px;font-size:13px;line-height:1.5>{ls if vi.get('real_mode') else 'Chưa có lệnh tiền thật nào chốt (Chỉ ghi lịch sử Tiền thật).'}</div></div>"
    )

@app.route("/nap_von")
def web_nap_von():
    try:
        st = request.args.get("so_tien", "0")
        phong_crypto.nap_von_ao(st)
    except Exception as e:
        print("Loi nap von:", e)
    return redirect("/")

@app.route("/rut_von")
def web_rut_von():
    try:
        st = request.args.get("so_tien", "0")
        phong_crypto.dieu_chinh_von_ao("rut", st)
    except Exception as e:
        print("Loi rut von:", e)
    return redirect("/")

@app.route("/reset")
def web_reset():
    phong_crypto.reset_vi_ao()
    return redirect("/")

if BOT_TOKEN:
    bot = telebot.TeleBot(BOT_TOKEN)
    try:
        bot.remove_webhook()
        bot.set_my_commands([BotCommand("baocao", "Vốn, Lời/Lỗ & Thời gian"), BotCommand("lichsu", "Lịch sử thời gian lệnh"), BotCommand("reset", "Reset ví 4 USDT")])
    except Exception:
        pass

    @bot.message_handler(func=lambda m: m.text in ["/start", "/baocao", "/vitien", "📊 Báo cáo"])
    def bc(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, "⏳ Đang tính toán Vốn, Lời/Lỗ & Thời gian...", reply_markup=kb())
            bot.send_message(m.chat.id, phong_crypto.xem_bao_cao_nhanh(), reply_markup=kb())

    @bot.message_handler(func=lambda m: m.text in ["/lichsu", "📜 Lịch sử"])
    def ls(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, phong_crypto.xem_lich_su(), reply_markup=kb())

    @bot.message_handler(func=lambda m: m.text in ["/reset", "⚡ Quét ngay", "⏯️ Bật/Tắt Auto", "🚨 Chốt lệnh ngay", "🗺️ Lộ trình", "🔄 Quét ngay", "🔄 Reset ví"])
    def rs(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, "⚠️ Cảnh báo: Thao tác này sẽ xóa toàn bộ lịch sử và đưa vốn về 4 USDT.\nGõ chính xác /xacnhan_reset để thực hiện.", reply_markup=kb())

    @bot.message_handler(func=lambda m: m.text == "/xacnhan_reset")
    @bot.message_handler(commands=["napvon"])
    @bot.message_handler(func=lambda m: m.text and ("/auto" in m.text or "Bật/Tắt Auto" in m.text))
    def cmd_auto_toggle(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, phong_crypto.bat_tat_auto(), reply_markup=kb())

    @bot.message_handler(func=lambda m: m.text and ("/chotngay" in m.text or "Chốt lệnh ngay" in m.text))
    @bot.message_handler(func=lambda m: m.text and ("/lotrinh" in m.text or "Lộ trình" in m.text))
    def cmd_lo_trinh(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, phong_crypto.tinh_lo_trinh(), reply_markup=kb())

    def cmd_chot_ngay(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, phong_crypto.chot_lenh_khan_cap(), reply_markup=kb())

    def cmd_nap_von(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            parts = m.text.split()
            if len(parts) < 2:
                bot.send_message(m.chat.id, "💡 Nhập số USDT muốn nạp thêm. Ví dụ: /napvon 10", reply_markup=kb())
            else:
                bot.send_message(m.chat.id, phong_crypto.nap_von_ao(parts[1]), reply_markup=kb())

    def rs_ok(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            bot.send_message(m.chat.id, phong_crypto.reset_vi_ao(), reply_markup=kb())

    @bot.message_handler(func=lambda m: m.text and ("/quet" in m.text or "Quét ngay" in m.text))
    def qn(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            now_vn = phong_crypto.now_vn()
            if now_vn.hour == 23 and now_vn.minute == 0 and getattr(loop, "last_daily", "") != now_vn.strftime("%Y-%m-%d"):
                loop.last_daily = now_vn.strftime("%Y-%m-%d")
                if ADMIN_ID != 0:
                    bot.send_message(ADMIN_ID, "🌙 TỔNG KẾT CUỐI NGÀY (23:00):\n\n" + phong_crypto.xem_bao_cao_nhanh())
            tb = phong_crypto.chay_chu_ky_giao_dich()
            bot.send_message(m.chat.id, tb if tb else "🔍 Đã quét xong chu kỳ: Chưa có tín hiệu khớp/đóng lệnh mới.", reply_markup=kb())

    @bot.message_handler(func=lambda m: m.text == "🌐 Web Admin")
    def wb(m):
        if ADMIN_ID == 0 or m.chat.id == ADMIN_ID:
            u1 = "https://angel-crypto-matrix." + "onrender.com"
            u2 = "https://hatbot02-gbnw." + "onrender.com"
            bot.send_message(m.chat.id, f"🌐 Web Crypto Admin: {u1}\n🌐 Web AI Admin: {u2}", reply_markup=kb())

    def loop():
        while True:
            try:
                if ADMIN_ID != 0:
                    now_vn = phong_crypto.now_vn()
                    if now_vn.hour == 23 and now_vn.minute == 0 and getattr(loop, "last_daily", "") != now_vn.strftime("%Y-%m-%d"):
                        loop.last_daily = now_vn.strftime("%Y-%m-%d")
                        if ADMIN_ID != 0:
                            bot.send_message(ADMIN_ID, "🌙 TỔNG KẾT CUỐI NGÀY (23:00):\n\n" + phong_crypto.xem_bao_cao_nhanh())
                    tb = phong_crypto.chay_chu_ky_giao_dich()
                    if tb:
                        bot.send_message(ADMIN_ID, tb, reply_markup=kb())
            except Exception:
                pass
            time.sleep(10)

    threading.Thread(target=loop, daemon=True).start()
def run_poll():
    while True:
        try:
            bot.remove_webhook()
            bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
        except Exception as e:
            print("Loi polling:", e)
            time.sleep(5)
threading.Thread(target=run_poll, daemon=True).start()

@app.route("/ping")
def ping():
    return "OK", 200

if __name__ == "__main__":
    if globals().get("bot"):
        @bot.message_handler(commands=["webkey", "khoa"])
        def _cmd_webkey(m):
            if m.from_user.id == int(os.environ.get("ADMIN_ID", "0").strip() or "0"):
                bot.reply_to(m, f"🔐 Mã mở khóa Web Admin: <code>{auth_lock.gen_otp()}</code> (10 phút)", parse_mode="HTML")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

import os as _os
if not _os.environ.get("_BOT_POLL_STARTED"):
    _os.environ["_BOT_POLL_STARTED"] = "1"
    threading.Thread(target=run_poll, daemon=True).start()
