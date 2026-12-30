import os, time, threading, telebot
from telebot.types import BotCommand, ReplyKeyboardMarkup, KeyboardButton
from flask import Flask, redirect
import phong_crypto

BOT_TOKEN = os.environ.get("CRYPTO_BOT_TOKEN", "").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0").strip() or "0")
app = Flask(__name__)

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
    vg, sd = vi.get("von_goc", 4.0), vi["so_du"]
    tg_chay = phong_crypto.fmt_duration(time.time() - vi.get("bat_dau_ts", int(time.time())))
    if vi["dang_giu"]:
        s, gm = vi["dang_giu"], vi["gia_mua"]
        gtb = vi["so_luong"] * gmap.get(s, gm) * (1 - phong_crypto.PHI_SAN)
        tong_lai = gtb - vg
        tg_giu = phong_crypto.fmt_duration(time.time() - vi.get("ts_vao", int(time.time())))
        tt_str = f"{s} @ {gm} (từ {vi.get('gio_vao','--')} | giữ {tg_giu})"
    else:
        tong_lai = sd - vg
        tt_str = "Đang cầm USDT (Chờ tín hiệu)"
    tong_pct = (tong_lai / vg) * 100
    mau = "#22c55e" if tong_lai >= 0 else "#ef4444"
    rows = "".join([f"<tr><td>{s}</td><td>{g}</td><td>{v:.3f}</td><td>{r}</td><td>{vl}x</td></tr>" for s, g, v, r, vl in mt])
    ls = "<br><br>".join(vi["lich_su"][-10:]).replace("\n", "<br>") or "Chưa có lệnh nào chốt."
    u_ai = "https://hatbot02-gbnw." + "onrender.com"
    return (
        "<meta charset=utf-8><meta name=viewport content=width=device-width,initial-scale=1><meta http-equiv=refresh content=30>"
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
        f"<div class=grid><div class=box><div class=lbl>Vốn Gốc / Hiện Tại</div><div class=val>{vg:.2f} → {sd:.4f}$</div></div>"
        f"<div class=box><div class=lbl>Tổng Lời / Lỗ Ròng</div><div class=val style=color:{mau}>{tong_lai:+.4f}$ ({tong_pct:+.2f}%)</div></div>"
        f"<div class=box><div class=lbl>Thời Gian Chạy</div><div class=val style=font-size:14px>{tg_chay}</div><div style=font-size:11px;color:#64748b>Từ {vi.get('bat_dau_str','--')}</div></div>"
        f"<div class=box><div class=lbl>Tỷ Lệ Thắng</div><div class=val>{vi['thang']}/{vi['tong_lenh']} lệnh</div></div></div>"
        f"<div class=box style=margin-bottom:12px><div class=lbl>Vị Thế Giao Dịch Hiện Tại</div><div style=margin-top:6px;font-size:14px;font-weight:bold>{tt_str}</div></div>"
        """<div class=box style=margin-bottom:12px>
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
  <div class=lbl style="margin:0">BIỂU ĐỒ NẾN TRỰC TIẾP (15M)</div>
  <div id="tv-btns" style="display:flex;gap:4px">
    <button onclick="setTv('OKX:BTCUSDT',this)" style="background:#f59e0b;color:#000;border:none;border-radius:4px;padding:3px 7px;font-size:11px;font-weight:bold;cursor:pointer">BTC</button>
    <button onclick="setTv('OKX:ETHUSDT',this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">ETH</button>
    <button onclick="setTv('OKX:SOLUSDT',this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">SOL</button>
    <button onclick="setTv('OKX:SUIUSDT',this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">SUI</button>
    <button onclick="setTv('OKX:DOGEUSDT',this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">DOGE</button>
  </div>
</div>
<div style="height:260px;border-radius:8px;overflow:hidden;border:1px solid #1e293b">
  <iframe id="tv-frame" src="about:blank" style="width:100%;height:100%;border:none"></iframe>
</div>
<div class=lbl style="margin:12px 0 6px 0">BIỂU ĐỒ NHIỆT RSI & DÒNG TIỀN (VOL)</div>
<div id="okx-bars" style="display:flex;flex-direction:column;gap:6px"></div>
<script>
function setfunction setTv(sym, btn){
  localStorage.setItem("sel_tv", sym);
  document.getElementById("tv-frame").src="https://tradingview.com://tradingview.com"+sym+"&interval=15&theme=dark&style=1&locale=vi_VN&hide_top_toolbar=1&hide_legend=1&save_image=0";
  document.querySelectorAll("#tv-btns button").forEach(b=>{b.style.background="#1e293b";b.style.color="#fff";b.style.fontWeight="normal";});
  if(btn){btn.style.background="#f59e0b";btn.style.color="#000";btn.style.fontWeight="bold";}
}
window.addEventListener("load",function(){
  const saved=localStorage.getItem("sel_tv")||"OKX:BTCUSDT";
  const coin=saved.replace("OKX:","").replace("USDT","");
  let targetBtn=null;
  document.querySelectorAll("#tv-btns button").forEach(b=>{if(b.innerText===coin)targetBtn=b;});
  setTv(saved, targetBtn);
  ySelectorAll("table tr");
  const box=document.getElementById("okx-bars");
  rows.forEach((r,i)=>{
    if(i===0)return;
    const td=r.querySelectorAll("td");
    if(td.length>=5){
      const pair=td[0].innerText.replace("-USDT","");
      const rsi=parseFloat(td[3].innerText)||50;
      const vol=parseFloat(td[4].innerText)||1;
      const c=rsi>=65?"#ef4444":(rsi<=35?"#10b981":"#3b82f6");
      const w=Math.min(100,Math.max(10,rsi));
      box.innerHTML+=`<div style="display:flex;align-items:center;gap:8px;font-size:11px"><span style="width:38px;font-weight:bold;color:#e2e8f0">${pair}</span><div style="flex:1;background:#0f172a;height:10px;border-radius:5px;overflow:hidden;border:1px solid #1e293b"><div style="width:${w}%;height:100%;background:${c}"></div></div><span style="width:82px;text-align:right;color:#94a3b8">RSI ${rsi} | ${vol}x</span></div>`;
    }
  });
});
</script>
</div>""" + '<div class=box style=margin-bottom:12px>\n<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">\n  <div class=lbl style="margin:0">BIỂU ĐỒ ĐƯỜNG GIÁ OKX (15M)</div>\n  <div id="tv-btns" style="display:flex;gap:4px">\n    <button onclick="setTv(BTC-USDT,this)" style="background:#f59e0b;color:#000;border:none;border-radius:4px;padding:3px 7px;font-size:11px;font-weight:bold;cursor:pointer">BTC</button>\n    <button onclick="setTv(ETH-USDT,this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">ETH</button>\n    <button onclick="setTv(SOL-USDT,this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">SOL</button>\n    <button onclick="setTv(SUI-USDT,this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">SUI</button>\n    <button onclick="setTv(DOGE-USDT,this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">DOGE</button>\n  </div>\n</div>\n<div style="position:relative;height:200px;background:#090d16;border-radius:8px;border:1px solid #1e293b;padding:8px">\n  <div id="line-info" style="position:absolute;top:8px;left:10px;font-size:11px;color:#94a3b8;z-index:2">Đang tải biểu đồ đường...</div>\n  <canvas id="okx-canvas" style="width:100%;height:100%;display:block"></canvas>\n</div>\n<div class=lbl style="margin:12px 0 6px 0">CHỈ SỐ SỨC MẠNH RSI & VOL</div>\n<div id="okx-bars" style="display:flex;flex-direction:column;gap:7px"></div>\n<script>\nlet curPair = localStorage.getItem("sel_okx") || "BTC-USDT";\n\nasync function drawLineChart(){\n  try{\n    const u = "https://www.okx.com/api/v5/market/candles?instId=://okx.com" + curPair + "&bar=15m&limit=40";\n    const res = await fetch(u);\n    const js = await res.json();\n    if(!js.data || !js.data.length) return;\n    const pts = js.data.reverse().map(c=>+c[4]);\n    const first = pts[0], last = pts[pts.length-1];\n    const chg = (((last - first)/first)*100).toFixed(2);\n    const isUp = last >= first;\n    const col = isUp ? "#10b981" : "#ef4444";\n    document.getElementById("line-info").innerHTML = `<b style="color:#fff">${curPair}</b> &nbsp; Giá: <b style="color:${col}">${last}</b> (${chg>=0?"+":""}${chg}%)`;\n\n    const cv = document.getElementById("okx-canvas");\n    const dpr = window.devicePixelRatio || 1;\n    const rect = cv.getBoundingClientRect();\n    cv.width = rect.width * dpr;\n    cv.height = rect.height * dpr;\n    const ctx = cv.getContext("2d");\n    ctx.scale(dpr, dpr);\n    const W = rect.width, H = rect.height;\n    ctx.clearRect(0,0,W,H);\n\n    const maxP = Math.max(...pts);\n    const minP = Math.min(...pts);\n    const padT = 28, padB = 12, plotH = H - padT - padB;\n    const toY = v => padT + plotH * (1 - (v - minP) / (maxP - minP || 1));\n    const step = W / (pts.length - 1);\n\n    ctx.strokeStyle = "#1e293b";\n    ctx.lineWidth = 1;\n    for(let i=0;i<=3;i++){\n      const y = padT + (plotH/3)*i;\n      ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke();\n    }\n\n    const grad = ctx.createLinearGradient(0, padT, 0, H);\n    grad.addColorStop(0, isUp ? "rgba(16,185,129,0.35)" : "rgba(239,68,68,0.35)");\n    grad.addColorStop(1, "rgba(9,13,22,0)");\n\n    ctx.beginPath();\n    pts.forEach((v, i)=>{\n      const x = i * step, y = toY(v);\n      if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);\n    });\n    ctx.strokeStyle = col;\n    ctx.lineWidth = 2.2;\n    ctx.stroke();\n\n    ctx.lineTo(W, H);\n    ctx.lineTo(0, H);\n    ctx.closePath();\n    ctx.fillStyle = grad;\n    ctx.fill();\n\n    const lx = (pts.length - 1) * step, ly = toY(last);\n    ctx.beginPath();\n    ctx.arc(lx, ly, 4, 0, Math.PI * 2);\n    ctx.fillStyle = col;\n    ctx.fill();\n  }catch(e){}\n}\n\nfunction setTv(pair, btn){\n  curPair = pair;\n  localStorage.setItem("sel_okx", pair);\n  document.querySelectorAll("#tv-btns button").forEach(b=>{b.style.background="#1e293b";b.style.color="#fff";b.style.fontWeight="normal";});\n  if(btn){btn.style.background="#f59e0b";btn.style.color="#000";btn.style.fontWeight="bold";}\n  drawLineChart();\n}\n\nfunction renderBars(){\n  const box = document.getElementById("okx-bars");\n  if(!box) return;\n  box.innerHTML = "";\n  const text = document.body.innerText;\n  const pairs = ["BTC-USDT","ETH-USDT","SOL-USDT","SUI-USDT","DOGE-USDT"];\n  pairs.forEach(pr=>{\n    const re = new RegExp(pr + "\\\\s+[0-9.]+\\\\s+[0-9.]+\\\\s+([0-9.]+)\\\\s+([0-9.]+)x");\n    const m = text.match(re);\n    if(m){\n      const name = pr.replace("-USDT","");\n      const rsi = parseFloat(m[1]);\n      const vol = parseFloat(m[2]);\n      const c = rsi>=70?"#ef4444":(rsi<=35?"#10b981":"#f59e0b");\n      const w = Math.min(100, Math.max(8, rsi));\n      box.innerHTML += `<div style="display:flex;align-items:center;gap:8px;font-size:11px"><span style="width:38px;font-weight:bold;color:#e2e8f0">${name}</span><div style="flex:1;background:#0f172a;height:8px;border-radius:4px;overflow:hidden;border:1px solid #1e293b"><div style="width:${w}%;height:100%;background:${c}"></div></div><span style="width:88px;text-align:right;color:#94a3b8">RSI ${rsi} | ${vol}x</span></div>`;\n    }\n  });\n}\n\nwindow.addEventListener("load", function(){\n  const coin = curPair.replace("-USDT","");\n  let targetBtn = null;\n  document.querySelectorAll("#tv-btns button").forEach(b=>{if(b.innerText===coin)targetBtn=b;});\n  setTv(curPair, targetBtn);\n  renderBars();\n  setInterval(drawLineChart, 5000);\n});\n</script>\n</div>' + f"<div class=box style=margin-bottom:12px><div class=lbl>Ma Trận OKX (Tự làm mới 30s)</div><table><tr><th>Cặp</th><th>Giá</th><th>Vec</th><th>RSI</th><th>Vol</th></tr>{rows}</table></div>"
        f"<div class=box><div class=lbl>Lịch Sử Thời Gian Giao Dịch</div><div style=margin-top:8px;font-size:13px;line-height:1.5>{ls}</div></div>"
    )

@app.route("/nap_von")
def web_nap_von():
    st = request.args.get("so_tien", "0")
    phong_crypto.nap_von_ao(st)
    return "<script>location.href='/';</script>"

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
            time.sleep(45)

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
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
