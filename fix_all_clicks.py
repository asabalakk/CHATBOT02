import py_compile

with open("auth_lock.py", "r", encoding="utf-8") as f:
    txt = f.read()

# 1. Sua triet de 2 cho escape bi hong trong auth_lock.py
txt = txt.replace(r'split(/\s+/)', 'split(" ")')
txt = txt.replace(r'match(/([A-Z0-9]+-USDT)\s*@\s*([0-9.]+)/)', 'split("@")')

# 2. Chen bo gan su kien click truc tiep (khong dung regex, khong dung onclick HTML)
clean_click_binder = """
<script>
window.angelToast = function(msg, isErr){
  var t = document.getElementById("angel-toast");
  if(!t){
    t = document.createElement("div");
    t.id = "angel-toast";
    t.style.cssText = "position:fixed;top:16px;left:50%;transform:translateX(-50%);background:#0f172a;color:#38bdf8;border:2px solid #38bdf8;padding:12px 18px;border-radius:12px;font-size:14px;font-weight:800;z-index:2147483647;box-shadow:0 8px 25px rgba(0,0,0,0.9);max-width:92%;text-align:center;";
    document.body.appendChild(t);
  }
  t.style.borderColor = isErr ? "#ef4444" : "#38bdf8";
  t.style.color = isErr ? "#fca5a5" : "#38bdf8";
  t.innerText = msg;
  t.style.display = "block";
};

window.doBotMode = async function(m){
  window.angelToast("⏳ Đang gửi lệnh: " + m + "...", false);
  try{
    var r = await fetch("/api/mode", {
      credentials: "same-origin",
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({mode: m})
    });
    var j = await r.json();
    window.angelToast(j.msg || "✅ Thành công!", !j.ok);
    setTimeout(function(){ location.reload(); }, 1000);
  }catch(e){
    window.angelToast("❌ Lỗi mạng: " + e.message, true);
  }
};

window.doSimWallet = async function(act){
  var inp = document.querySelector("input");
  var val = inp ? parseFloat(inp.value) : 0;
  if(!val || val <= 0){
    var p = prompt(act === "nap" ? "Nhập số USDT ảo NẠP THÊM:" : "Nhập số USDT ảo RÚT BỚT:", "10");
    val = parseFloat(p);
  }
  if(!val || isNaN(val) || val <= 0) return;
  window.angelToast("⏳ Đang cập nhật ví ảo...", false);
  try{
    var r = await fetch("/api/sim_wallet", {
      credentials: "same-origin",
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({action: act, amount: val})
    });
    var j = await r.json();
    window.angelToast(j.msg || "✅ Đã cập nhật ví!", !j.ok);
    setTimeout(function(){ location.reload(); }, 1000);
  }catch(e){
    window.angelToast("❌ Lỗi mạng: " + e.message, true);
  }
};

document.addEventListener("click", function(e){
  var el = e.target.closest("button");
  if(!el) return;
  var lb = (el.innerText || "").trim();
  if(lb.includes("Mô phỏng")){ e.preventDefault(); e.stopPropagation(); window.doBotMode("sim"); }
  else if(lb.includes("Tiền thật")){ e.preventDefault(); e.stopPropagation(); window.doBotMode("real"); }
  else if(lb.includes("Bán & Dừng")){ e.preventDefault(); e.stopPropagation(); window.doBotMode("stop_all"); }
  else if(lb.includes("CHỐT LỆNH TAY")){ e.preventDefault(); e.stopPropagation(); window.doBotMode("sell_now"); }
  else if(lb.includes("Nạp vốn")){ e.preventDefault(); e.stopPropagation(); window.doSimWallet("nap"); }
  else if(lb.includes("Rút vốn")){ e.preventDefault(); e.stopPropagation(); window.doSimWallet("rut"); }
}, true);
</script>
"""

if "window.doBotMode" not in txt:
    txt = txt.replace("</body>", clean_click_binder + "\n</body>")

with open("auth_lock.py", "w", encoding="utf-8") as f:
    f.write(txt)

py_compile.compile("auth_lock.py", doraise=True)
print("DA KICH HOAT EVENT DELEGATION TOAN CUC CHO TAT CA CAC NUT!")
