import py_compile

# 1. THEM HAM NAP / RUT VON MO PHONG TRONG phong_crypto.py
with open("phong_crypto.py", "r", encoding="utf-8") as f:
    p_txt = f.read()

nap_rut_fn = '''
def dieu_chinh_von_ao(hanh_dong, so_tien):
    if trang_thai_vi.get("real_mode", False):
        return {"ok": False, "msg": "⚠️ Đang ở chế độ TIỀN THẬT! Hãy chuyển sang Mô phỏng để nạp/rút vốn ảo."}
    try:
        amt = round(float(so_tien), 2)
    except Exception:
        return {"ok": False, "msg": "❌ Số tiền không hợp lệ!"}
    if amt <= 0:
        return {"ok": False, "msg": "❌ Vui lòng nhập số USDT lớn hơn 0!"}

    vg = float(trang_thai_vi.get("von_goc", 4.0))
    sd = float(trang_thai_vi.get("so_du", 4.0))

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
'''

if "def dieu_chinh_von_ao(" not in p_txt:
    p_txt = p_txt.replace("def set_che_do(", nap_rut_fn + "\ndef set_che_do(", 1)
    with open("phong_crypto.py", "w", encoding="utf-8") as f:
        f.write(p_txt)
    py_compile.compile("phong_crypto.py", doraise=True)

# 2. THEM API ROUTE & NUT "- RÚT VỐN" TREN GIAO DIEN TRONG auth_lock.py
with open("auth_lock.py", "r", encoding="utf-8") as f:
    a_txt = f.read()

api_route = '''
@app.route("/api/sim_wallet", methods=["POST"])
def _api_sim_wallet():
    import phong_crypto
    data = request.get_json(silent=True) or {}
    act = data.get("action", "")
    amt = data.get("amount", 0)
    return jsonify(phong_crypto.dieu_chinh_von_ao(act, amt))
'''

if "/api/sim_wallet" not in a_txt:
    a_txt = a_txt.replace('@app.route("/api/mode", methods=["POST"])', api_route + '\n@app.route("/api/mode", methods=["POST"])', 1)

ui_wallet_js = r"""
window.simWalletAction = async function(act){
  let inp = document.querySelector('input[placeholder*="USDT"]');
  let val = inp ? parseFloat(inp.value) : 0;
  if(!val || val <= 0){
    val = parseFloat(prompt(act === "nap" ? "Nhập số USDT ảo muốn NẠP THÊM:" : "Nhập số USDT ảo muốn RÚT BỚT:", "10"));
  }
  if(!val || isNaN(val) || val <= 0) return;

  let toast = document.getElementById("angel-toast");
  if(!toast){
    toast = document.createElement("div");
    toast.id = "angel-toast";
    toast.style.cssText = "position:fixed;top:20px;left:50%;transform:translateX(-50%);background:#0f172a;color:#38bdf8;border:2px solid #38bdf8;padding:12px 18px;border-radius:12px;font-size:14px;font-weight:700;z-index:999999;box-shadow:0 8px 25px rgba(0,0,0,0.8);max-width:90%;text-align:center;";
    document.body.appendChild(toast);
  }
  toast.innerText = "⏳ Đang cập nhật ví mô phỏng...";
  toast.style.display = "block";

  try{
    const r = await fetch("/api/sim_wallet", {
      credentials: "same-origin",
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({action: act, amount: val})
    });
    const j = await r.json();
    toast.innerText = j.msg || "Đã cập nhật ví ảo!";
    if(inp) inp.value = "";
    setTimeout(() => { toast.style.display = "none"; location.reload(); }, 1200);
  }catch(e){
    toast.innerText = "❌ Lỗi kết nối!";
  }
};

setInterval(function(){
  try{
    // Gan su kien cho nut "+ Nạp vốn" va chen them nut "- Rút vốn" ben canh
    document.querySelectorAll("button").forEach(btn => {
      if(btn.innerText && btn.innerText.includes("Nạp vốn") && !btn.dataset.hooked){
        btn.dataset.hooked = "1";
        btn.onclick = function(e){ e.preventDefault(); window.simWalletAction("nap"); };
        const rutBtn = document.createElement("button");
        rutBtn.innerText = "- Rút vốn";
        rutBtn.style.cssText = "background:#f59e0b;color:#0f172a;border:none;padding:6px 10px;border-radius:8px;font-weight:800;font-size:12px;cursor:pointer;margin-left:4px;";
        rutBtn.onclick = function(e){ e.preventDefault(); window.simWalletAction("rut"); };
        btn.parentNode.insertBefore(rutBtn, btn.nextSibling);
      }
    });

    // Doi nhan VỐN GỐC / HIỆN TẠI thanh VỐN ẢO MÔ PHỎNG cho de phan biet
    document.querySelectorAll("div, span, p").forEach(el => {
      if(el.children.length === 0 && el.innerText.trim().toUpperCase() === "VỐN GỐC / HIỆN TẠI"){
        el.innerHTML = '🧪 VỐN ẢO MÔ PHỎNG (GỐC &rarr; HIỆN TẠI)';
        el.style.color = "#38bdf8";
      }
    });
  }catch(e){}
}, 1500);
"""

if "window.simWalletAction" not in a_txt:
    a_txt = a_txt.replace("<script>", "<script>\n" + ui_wallet_js + "\n", 1)

with open("auth_lock.py", "w", encoding="utf-8") as f:
    f.write(a_txt)
py_compile.compile("auth_lock.py", doraise=True)
print("DA THEM NUT NAP/RUT VON AO & NHAN VI MO PHONG THANH CONG!")
