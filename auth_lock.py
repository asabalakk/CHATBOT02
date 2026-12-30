import os, time, random
from flask import request, session, redirect, jsonify

_OTP = {"code": "", "exp": 0}

_HTML = """<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Khóa Bảo Mật - Angel Crypto</title>
<style>
  body{background:#060913;color:#e2e8f0;font-family:sans-serif;display:flex;align-items:center;justify-content:center;height:100vh;margin:0;padding:16px}
  .card{background:#0f172a;border:1px solid #1e293b;border-radius:14px;padding:24px;width:100%;max-width:340px;text-align:center;box-shadow:0 10px 30px rgba(0,0,0,0.5)}
  h2{margin:0 0 8px;color:#f59e0b;font-size:18px}
  p{font-size:13px;color:#94a3b8;margin:0 0 18px}
  input{width:100%;box-sizing:border-box;padding:12px;border-radius:8px;border:1px solid #334155;background:#090d16;color:#fff;font-size:20px;text-align:center;letter-spacing:6px;margin-bottom:12px}
  button{width:100%;padding:11px;border:none;border-radius:8px;font-weight:bold;font-size:14px;cursor:pointer;margin-bottom:10px}
  .btn-send{background:#1e293b;color:#38bdf8;border:1px solid #334155}
  .btn-ok{background:#f59e0b;color:#000}
  .msg{font-size:12px;color:#10b981;min-height:18px;margin-bottom:8px}
  .err{font-size:12px;color:#ef4444;margin-bottom:8px}
</style></head><body><div class="card">
  <h2>🔒 ANGEL CRYPTO LOCKED</h2>
  <p>Xác thực qua Telegram Bot của Admin để mở khóa giao diện</p>
  <div id="st" class="msg"></div>
  <div class="err">__ERR__</div>
  <button type="button" class="btn-send" onclick="getOtp()">📲 Gửi mã 6 số về Telegram</button>
  <form method="post">
    <input name="otp" type="tel" maxlength="6" placeholder="••••••" required>
    <button type="submit" class="btn-ok">🔓 MỞ KHÓA TRANG ADMIN</button>
  </form>
</div>
<script>
  async function getOtp(){
    const st=document.getElementById("st");
    st.innerText="Đang gửi mã qua Telegram...";
    const r=await fetch("/send_otp",{method:"POST"});
    const j=await r.json();
    st.style.color=j.ok?"#10b981":"#ef4444";
    st.innerText=j.msg;
  }
</script></body></html>"""

def gen_otp():
    c = str(random.randint(100000, 999999))
    _OTP["code"] = c
    _OTP["exp"] = time.time() + 600
    return c

def init_lock(app, get_bot):
    app.secret_key = os.environ.get("BOT_TOKEN", "angel_crypto_secret_2026")

    @app.before_request
    def _guard():
        if request.path in ("/ping", "/login", "/send_otp"):
            return None
        if not session.get("auth_ok"):
            if request.path.startswith("/api/"):
                return jsonify({"err": "locked"}), 401
            return redirect("/login")

    @app.route("/send_otp", methods=["POST"])
    def _send():
        try:
            aid = int(os.environ.get("ADMIN_ID", "0").strip() or "0")
            if not aid:
                return jsonify({"ok": False, "msg": "Chưa cài ADMIN_ID trên Render!"})
            b = get_bot()
            if not b:
                return jsonify({"ok": False, "msg": "Bot Telegram chưa sẵn sàng!"})
            code = gen_otp()
            b.send_message(aid, f"🔐 <b>MÃ MỞ KHÓA WEB ADMIN</b>\n👉 Mã OTP: <code>{code}</code>\n⏳ Hiệu lực: 10 phút", parse_mode="HTML")
            return jsonify({"ok": True, "msg": "Đã gửi mã 6 số về Telegram của bạn!"})
        except Exception as e:
            return jsonify({"ok": False, "msg": f"Lỗi: {e}"})

    @app.route("/login", methods=["GET", "POST"])
    def _login():
        err = ""
        if request.method == "POST":
            c = request.form.get("otp", "").strip()
            if c and c == _OTP["code"] and time.time() <= _OTP["exp"]:
                session["auth_ok"] = True
                _OTP["code"] = ""
                return redirect("/")
            err = "Mã xác thực không đúng hoặc đã hết hạn!"
        return _HTML.replace("__ERR__", err)

    @app.route("/logout")
    def _logout():
        session.clear()
        return redirect("/login")
