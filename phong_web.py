import os, json, time
from datetime import datetime, timedelta
from flask import request, session, redirect, url_for, render_template_string
START_TIME = time.time()
FILE_CFG = "cau_hinh_web.json"
def lay_pass_web():
    cfg = doc_j(FILE_CFG, {})
    ad = cfg.get("sep") or os.environ.get("BOSS_PIN") or os.environ.get("MATRIX_PIN", "88889999").strip()
    nv = cfg.get("nhanvien") or os.environ.get("STAFF_PIN", "123456").strip()
    return ad, nv
def doi_pass_web(role_acc, new_pass):
    cfg = doc_j(FILE_CFG, {})
    cfg[role_acc] = str(new_pass).strip()
    ghi_j(FILE_CFG, cfg)

FILE_KT, FILE_KN, FILE_LOI = "so_ketoan.json", "so_khieunai.json", "nhat_ky_loi.json"
def doc_j(p, d):
    try:
        return json.load(open(p, "r", encoding="utf-8")) if os.path.exists(p) else d
    except Exception:
        return d
def ghi_j(p, d):
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
def ghi_nhan_loi(msg):
    a = doc_j(FILE_LOI, [])
    a.insert(0, {"tg": datetime.now().strftime("%H:%M:%S %d/%m/%Y"), "nd": str(msg)[:250]})
    ghi_j(FILE_LOI, a[:50])
def ghi_nhan_khieu_nai(uid, ten, nd):
    a = doc_j(FILE_KN, [])
    a.insert(0, {"id": round(time.time()*1000), "uid": uid, "ten": ten, "nd": nd, "tg": datetime.now().strftime("%H:%M %d/%m/%Y"), "tt": "Chờ xử lý"})
    ghi_j(FILE_KN, a[:100])
def get_up():
    s = int(time.time() - START_TIME)
    d, r = divmod(s, 86400); h, r = divmod(r, 3600); m, s = divmod(r, 60)
    return f"{d} ngày {h:02d}:{m:02d}:{s:02d}"
H_LOG = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ANGEL AI Login</title><style>body{background:#0b0f19;color:#fff;font-family:sans-serif;display:flex;justify-content:center;align-items:center;height:100vh;margin:0}.b{background:#111827;padding:28px;border-radius:14px;border:1px solid #1f2937;width:88%;max-width:340px}h2{color:#fbbf24;text-align:center}input,button{width:100%;padding:12px;margin:8px 0;border-radius:8px;box-sizing:border-box;font-size:15px}input{background:#1f2937;border:1px solid #374151;color:#fff}button{background:#f59e0b;border:none;color:#000;font-weight:700;cursor:pointer}.e{color:#f87171;text-align:center}</style></head><body><div class="b"><h2>👑 ANGEL AI SYSTEM</h2>{% if err %}<div class="e">{{err}}</div>{% endif %}<form method="POST"><input name="u" placeholder="Tài khoản (sep / nhanvien)" required><input type="password" name="p" placeholder="Mật mã" required><button>ĐĂNG NHẬP</button></form></div></body></html>"""
H_DB = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ANGEL AI Dashboard</title><script src="https://cdn.jsdelivr.net/npm/chart.js"></script><style>body{background:#0b0f19;color:#e2e8f0;font-family:sans-serif;margin:0;padding:14px}.top{display:flex;justify-content:space-between;align-items:center;background:#111827;padding:14px;border-radius:12px;border:1px solid #1f2937;margin-bottom:14px;flex-wrap:wrap;gap:8px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px}.c{background:#111827;border:1px solid #1f2937;padding:14px;border-radius:12px}.t{font-size:11px;color:#94a3b8;text-transform:uppercase}.v{font-size:20px;font-weight:700;margin-top:5px}.box{background:#111827;border:1px solid #1f2937;padding:14px;border-radius:12px;margin-bottom:14px}table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:8px;border-bottom:1px solid #1f2937;text-align:left}.btn{background:#10b981;color:#000;padding:4px 8px;border-radius:5px;text-decoration:none;font-weight:700;font-size:12px}</style></head><body><div class="top"><div><strong style="color:#fbbf24">ANGEL AI</strong> <span style="background:#fbbf24;color:#000;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:700">{{role.upper()}}</span></div><div><span style="color:#34d399;font-size:12px;margin-right:10px">● {{up}}</span><a href="/logout" style="color:#f87171;text-decoration:none;font-size:13px">Thoát</a></div></div><div class="grid">{% if role=="admin" %}<div class="c"><div class="t">Doanh thu Ngày</div><div class="v" style="color:#fbbf24">{{"{:,}".format(dt_ngay)}}đ</div></div><div class="c"><div class="t">Doanh thu Tháng</div><div class="v" style="color:#34d399">{{"{:,}".format(dt_thang)}}đ</div></div>{% endif %}<div class="c"><div class="t">Khách Ngày / Tháng</div><div class="v">{{k_ngay}} / {{k_thang}}</div></div><div class="c"><div class="t">Đơn OK / Tổng</div><div class="v">{{d_ok}} / {{d_tong}}</div></div><div class="c"><div class="t">Khiếu nại chờ</div><div class="v" style="color:#f87171">{{kn_cho}}</div></div></div><div class="box"><h4 style="margin:0 0 10px;color:#fbbf24">📈 Biểu Đồ 7 Ngày Gần Nhất</h4><canvas id="c1"></canvas></div><div class="box"><h4 style="margin:0 0 10px;color:#38bdf8">🍩 Tỷ Lệ Dịch Vụ</h4><canvas id="c2"></canvas></div><div class="box"><h4 style="margin:0 0 10px;color:#f87171">📩 Khiếu Nại Khách Hàng</h4><table><tr><th>Khách</th><th>Nội dung</th><th>Xử lý</th></tr>{% for k in ds_kn %}<tr><td>{{k.ten}}<br><small style="color:#64748b">{{k.tg}}</small></td><td>{{k.nd}}</td><td>{% if k.tt=="Chờ xử lý" %}<a href="/xuly_kn/{{k.id}}" class="btn">Duyệt</a>{% else %}<span style="color:#34d399">✔ Xong</span>{% endif %}</td></tr>{% else %}<tr><td colspan="3" style="text-align:center;color:#64748b">Trống</td></tr>{% endfor %}</table></div><div class="box"><h4 style="margin:0 0 10px;color:#fbbf24">🚨 Báo Lỗi Hệ Thống</h4><table><tr><th>Thời gian</th><th>Lỗi</th></tr>{% for l in ds_loi %}<tr><td style="color:#94a3b8">{{l.tg}}</td><td style="color:#fca5a5">{{l.nd}}</td></tr>{% else %}<tr><td colspan="2" style="text-align:center;color:#34d399">Hệ thống ổn định</td></tr>{% endfor %}</table></div><script>const ds=[{label:"Số đơn",data:{{v_don|tojson}},backgroundColor:"#38bdf8"}];if("{{role}}"==="admin")ds.push({label:"Tiền (nghìn đ)",data:{{v_tien|tojson}},backgroundColor:"#fbbf24"});new Chart(document.getElementById("c1"),{type:"bar",data:{labels:{{lbl7|tojson}},datasets:ds},options:{plugins:{legend:{labels:{color:"#fff"}}},scales:{x:{ticks:{color:"#94a3b8"}},y:{ticks:{color:"#94a3b8"}}}}});new Chart(document.getElementById("c2"),{type:"doughnut",data:{labels:{{dvl|tojson}},datasets:[{data:{{dvv|tojson}},backgroundColor:["#fbbf24","#38bdf8","#34d399","#f472b6","#a78bfa"]}]},options:{plugins:{legend:{position:"bottom",labels:{color:"#fff"}}}}});</script></body></html>"""
def khoi_tao_web(app):
    app.secret_key = os.environ.get("BOT_TOKEN", "angel_secret_2026")
    
    @app.route("/")
    def idx(): return redirect(url_for("login"))
    @app.route("/login", methods=["GET", "POST"])
    def login():
        err = ""
        P_AD, P_NV = lay_pass_web()
        if request.method == "POST":
            u, p = request.form.get("u","").strip().lower(), request.form.get("p","").strip()
            if u == "sep" and p == P_AD:
                session["role"] = "admin"; return redirect(url_for("dashboard"))
            if u == "nhanvien" and p == P_NV:
                session["role"] = "staff"; return redirect(url_for("dashboard"))
            err = "Sai tài khoản hoặc mật mã!"
        return render_template_string(H_LOG, err=err)
    @app.route("/logout")
    def logout():
        session.clear(); return redirect(url_for("login"))
    @app.route("/xuly_kn/<int:kid>")
    def xuly_kn(kid):
        if "role" not in session: return redirect(url_for("login"))
        ds = doc_j(FILE_KN, [])
        for x in ds:
            if x.get("id") == kid: x["tt"] = "Đã xử lý"
        ghi_j(FILE_KN, ds); return redirect(url_for("dashboard"))
    @app.route("/dashboard")
    def dashboard():
        if "role" not in session: return redirect(url_for("login"))
        kt = doc_j(FILE_KT, {"don_hang": []})
        ds = kt.get("don_hang", [])
        now = datetime.now()
        td, tm = now.strftime("%d/%m/%Y"), now.strftime("%m/%Y")
        dt_n = dt_t = d_ok = 0; kn_s, kt_s = set(), set(); dvc = {}
        dm = {(now - timedelta(days=i)).strftime("%d/%m"): [0, 0] for i in range(6, -1, -1)}
        for d in ds:
            tg, uid, gia = str(d.get("thoi_gian","")), d.get("uid",""), int(d.get("gia",0))
            tt, loai = str(d.get("trang_thai","")).upper(), str(d.get("loai","khac"))
            dvc[loai] = dvc.get(loai, 0) + 1
            if td in tg: kn_s.add(uid)
            if tm in tg: kt_s.add(uid)
            if any(k in tt for k in ["THANH_CONG", "DA_DUYET", "PAID"]):
                d_ok += 1
                if td in tg: dt_n += gia
                if tm in tg: dt_t += gia
                for k in dm:
                    if k in tg: dm[k][0] += 1; dm[k][1] += round(gia/1000)
        dskn, dsloi = doc_j(FILE_KN, []), doc_j(FILE_LOI, [])
        return render_template_string(H_DB, role=session["role"], up=get_up(), dt_ngay=dt_n, dt_thang=dt_t, k_ngay=len(kn_s), k_thang=len(kt_s), d_ok=d_ok, d_tong=len(ds), kn_cho=sum(1 for x in dskn if x.get("tt")=="Chờ xử lý"), ds_kn=dskn[:15], ds_loi=dsloi[:15], lbl7=list(dm.keys()), v_don=[v[0] for v in dm.values()], v_tien=[v[1] for v in dm.values()], dvl=list(dvc.keys()) or ["Trống"], dvv=list(dvc.values()) or [1])
