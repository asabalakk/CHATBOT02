import os, time, random, requests
from flask import request, session, redirect, jsonify

_OTP = {"code": "", "exp": 0}

_LOGIN_HTML = """<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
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
window.setBotMode = async function(m){
  const bd = document.getElementById("mode-badge");
  if(bd) bd.innerText = "⏳ Đang chuyển chế độ...";
  try{
    const r = await fetch("/api/mode", {
      credentials: "same-origin",
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({mode: m})
    });
    const j = await r.json();
    let toast = document.getElementById("angel-toast");
    if(!toast){
      toast = document.createElement("div");
      toast.id = "angel-toast";
      toast.style.cssText = "position:fixed;top:20px;left:50%;transform:translateX(-50%);background:#0f172a;color:#38bdf8;border:2px solid #38bdf8;padding:12px 18px;border-radius:12px;font-size:14px;font-weight:700;z-index:999999;box-shadow:0 8px 25px rgba(0,0,0,0.8);max-width:90%;text-align:center;";
      document.body.appendChild(toast);
    }
    toast.innerText = j.msg || (j.ok ? "Đã cập nhật chế độ!" : "Lỗi thao tác!");
    toast.style.display = "block";
    setTimeout(() => { 
      toast.style.display = "none"; 
      if(typeof loadAll === "function") loadAll();
      else location.reload();
    }, 1200);
  }catch(e){
    if(bd) bd.innerText = "❌ Lỗi: " + (e.message || "Kết nối");
  }
}

  async function getOtp(){
    const st=document.getElementById("st");
    st.innerText="Đang gửi mã qua Telegram...";
    const r=await fetch("/send_otp",{method:"POST"});
    const j=await r.json();
    st.style.color=j.ok?"#10b981":"#ef4444";
    st.innerText=j.msg;
  }
setTimeout(function(){ if(typeof updateModeUI==='function') updateModeUI(); }, 300);

setInterval(function(){
  try{
    // 1. Tim gia live & lenh dang giu de tinh Loi/Lo thoi gian thuc
    var activePair = "", entryPrice = 0;
    document.querySelectorAll("div, p, b, span").forEach(function(el){
      var t = (el.innerText || "").trim();
      if(!activePair && t.indexOf("-USDT @") !== -1){
        var idx = t.indexOf("-USDT @");
        var sub = t.substring(0, idx + 5).split(" ").pop();
        var after = t.substring(idx + 7).trim().split(" ")[0].replace(/,/g, "");
        if(sub && parseFloat(after) > 0){ activePair = sub; entryPrice = parseFloat(after); }
      }
    });

    var livePrice = 0;
    if(activePair){
      document.querySelectorAll("tr").forEach(function(tr){
        var tds = tr.querySelectorAll("td");
        if(tds.length >= 2 && tds[0].innerText.trim() === activePair){
          livePrice = parseFloat(tds[1].innerText.replace(/,/g, "").trim());
        }
      });
    }

    }catch(e){}
}, 1500);

</script>


<script>
let holdSecondsOffset = 0;
let lastHoldStr = "";

let holdStartMs = null;
let lastStartLabel = "";

setInterval(function() {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false);
    let node;
    while ((node = walker.nextNode())) {
        const val = node.nodeValue;
        if (val && val.indexOf("giữ ") !== -1 && val.indexOf("từ ") !== -1) {
            const idxTu = val.indexOf("từ ");
            const idxPipe = val.indexOf("|", idxTu);
            const idxEnd = val.indexOf(")", idxPipe);
            if (idxTu !== -1 && idxPipe !== -1 && idxEnd !== -1) {
                const startLabel = val.slice(idxTu + 3, idxPipe).trim();
                if (startLabel !== lastStartLabel) {
                    lastStartLabel = startLabel;
                    const parts = startLabel.split(" ");
                    const hm = parts[parts.length - 1].split(":");
                    const now = new Date();
                    const dt = new Date(now.getFullYear(), now.getMonth(), now.getDate(), parseInt(hm[0]), parseInt(hm[1]), 0);
                    if (dt.getTime() > now.getTime()) dt.setDate(dt.getDate() - 1);
                    holdStartMs = dt.getTime();
                }
                if (holdStartMs) {
                    const diffSec = Math.max(0, Math.floor((Date.now() - holdStartMs) / 1000));
                    const hh = String(Math.floor(diffSec / 3600)).padStart(2, "0");
                    const mm = String(Math.floor((diffSec % 3600) / 60)).padStart(2, "0");
                    const ss = String(diffSec % 60).padStart(2, "0");
                    const before = val.slice(0, idxTu);
                    const after = val.slice(idxEnd);
                    node.nodeValue = before + "từ " + startLabel + " | giữ " + hh + "h " + mm + "m " + ss + "s" + after;
                }
            }
        }
    }
}, 1000);

setInterval(async function() {
    try {
        const bodyText = document.body.innerText;
        const posMatch = bodyText.match(/([A-Z]+-USDT)\s*@\s*([0-9.]+)/);
        if (!posMatch) return;

        const pair = posMatch[1];
        const entryPrice = parseFloat(posMatch[2]);
        if (!entryPrice) return;

        // KẾT NỐI WEBSOCKET OKX THỜI GIAN THỰC CHO TOÀN BỘ BẢNG MA TRẬN
        if (!window._okxWsStarted) {
            window._okxWsStarted = true;
            function startOkxLive() {
                const ws = new WebSocket("wss://ws.okx.com:8443/ws/v5/public");
                const listCoins = ["BTC-USDT", "ETH-USDT", "SOL-USDT", "SUI-USDT", "DOGE-USDT"];
                ws.onopen = () => {
                    ws.send(JSON.stringify({
                        op: "subscribe",
                        args: listCoins.map(c => ({ channel: "tickers", instId: c }))
                    }));
                };
                ws.onmessage = (ev) => {
                    try {
                        const res = JSON.parse(ev.data);
                        if (!res.data || !res.data[0]) return;
                        const inst = res.data[0].instId;
                        const last = parseFloat(res.data[0].last);
                        if (!last) return;
                        if (window.updateOkxNativeChart) window.updateOkxNativeChart(inst, last);
                        // Đồng bộ điểm cuối trên biểu đồ thực (nếu đang hiển thị coin này)
                        if (window.activeChartCoin === inst || document.body.innerText.includes(inst + " Giá:")) {
                            if (window.myChart && window.myChart.data && window.myChart.data.datasets[0]) {
                                const ds = window.myChart.data.datasets[0].data;
                                if (ds.length > 0) { ds[ds.length - 1] = last; window.myChart.update("none"); }
                            }
                        }
                        document.querySelectorAll("table tr").forEach(row => {
                            const cells = row.querySelectorAll("td");
                            if (cells.length >= 2 && cells[0].innerText.trim() === inst) {
                                const oldP = parseFloat(cells[1].innerText.replace(/,/g, "")) || last;
                                cells[1].innerText = last < 1 ? last.toFixed(5) : last.toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
                                cells[1].style.color = last > oldP ? "#10b981" : (last < oldP ? "#ef4444" : "");
                            }
                        });
                        document.querySelectorAll("div, span").forEach(el => {
                            if (el.children.length === 0 && el.innerText.startsWith(inst + " Giá:")) {
                                el.innerText = el.innerText.replace(/Giá:\s*[0-9.,]+/, "Giá: " + (last < 1 ? last.toFixed(5) : last.toFixed(2)));
                            }
                        });
                    } catch (e) {}
                };
                ws.onclose = () => setTimeout(startOkxLive, 2000);
            }
            startOkxLive();
        }
        if (false) { // Tắt fetch cũ tránh giật nhịp WebSocket
        // Lấy giá trực tiếp từ OKX khớp 100% với biểu đồ và Ma trận
        const apiUrl = "https://okx.com/api/v5/market/ticker?instId=" + pair;
        const okxRes = await fetch(apiUrl);
        const okxData = await okxRes.json();
        const currentPrice = parseFloat(okxData.data[0].last);
        if (!currentPrice) return;

        // Đồng bộ giá mới nhất lên bảng MA TRẬN OKX
        document.querySelectorAll("table tr").forEach(function(row) {
            const cells = row.querySelectorAll("td");
            if (cells.length >= 2 && cells[0].innerText.trim() === pair) {
                cells[1].innerText = currentPrice.toString();
            }
        });

        }
        // Đồng bộ số dư VÍ ẢO hoặc VÍ THẬT
        const isReal = bodyText.includes("ĐANG CHẠY TIỀN THẬT");
        const activeWallet = isReal ? "VÍ THẬT" : "VÍ ẢO";
        let baseCap = 0;

        document.querySelectorAll("div").forEach(function(div) {
            if (div.innerText && div.innerText.includes(activeWallet) && div.innerText.includes("->") && div.innerText.length < 150) {
                const m = div.innerText.match(/([0-9.]+)\s*->\s*([0-9.]+)\$/);
                if (m) {
                    baseCap = parseFloat(m[1]);
                    const newBal = (baseCap / entryPrice) * currentPrice;
                    div.innerHTML = div.innerHTML.replace(/([0-9.]+)\s*->\s*[0-9.]+\$/, "$1 -> " + newBal.toFixed(4) + "$");
                }
            }
        });

        // Đồng bộ TỔNG LỜI / LỖ RÒNG khớp từng nhịp với giá và ma trận
        if (baseCap > 0) {
            const pnl = ((currentPrice - entryPrice) / entryPrice) * baseCap;
            const pnlPct = ((currentPrice - entryPrice) / entryPrice) * 100;
            const sign = pnl >= 0 ? "+" : "";
            const color = pnl >= 0 ? "#10b981" : "#ef4444";
            const newPnlText = sign + pnl.toFixed(4) + "$ (" + sign + pnlPct.toFixed(2) + "%)";

            document.querySelectorAll("div, span, p, h1, h2, h3, strong, b").forEach(function(el) {
                if (el.children.length === 0 && /^[+-]?[0-9.]+\$\s*\([+-]?[0-9.]+%\)$/.test(el.innerText.trim())) {
                    el.style.color = color;
                    el.innerText = newPnlText;
                }
            });
        }
    } catch (e) {}
}, 2000);
</script>


<script>
setInterval(function() {
    document.querySelectorAll("div").forEach(function(box) {
        if (box.innerText && box.innerText.indexOf("VỊ THẾ GIAO DỊCH HIỆN TẠI") !== -1 && box.innerText.indexOf("giữ ") !== -1 && box.children.length <= 5) {
            const raw = box.innerText;
            const idxTu = raw.indexOf("từ ");
            const idxPipe = raw.indexOf("|", idxTu);
            if (idxTu !== -1 && idxPipe !== -1) {
                const startStr = raw.slice(idxTu + 3, idxPipe).trim();
                const hm = startStr.split(" ").pop().split(":");
                if (hm.length === 2) {
                    const now = new Date();
                    const dt = new Date(now.getFullYear(), now.getMonth(), now.getDate(), Number(hm[0]), Number(hm[1]), 0);
                    if (dt.getTime() > now.getTime()) dt.setDate(dt.getDate() - 1);
                    const sec = Math.max(0, Math.floor((Date.now() - dt.getTime()) / 1000));
                    const hh = String(Math.floor(sec / 3600)).padStart(2, "0");
                    const mm = String(Math.floor((sec % 3600) / 60)).padStart(2, "0");
                    const ss = String(sec % 60).padStart(2, "0");
                    box.querySelectorAll("*").forEach(function(el) {
                        if (el.children.length === 0 && el.innerText.indexOf("giữ ") !== -1) {
                            const p1 = el.innerText.indexOf("giữ ");
                            const p2 = el.innerText.indexOf(")", p1);
                            if (p1 !== -1 && p2 !== -1) {
                                el.innerText = el.innerText.slice(0, p1) + "giữ " + hh + "h " + mm + "m " + ss + "s" + el.innerText.slice(p2);
                            }
                        }
                    });
                }
            }
        }
    });
}, 1000);
</script>

</body></html>"""

_CHART_INJECT = """
<script>
function renderTwoWallets(){
  try {
    var allDivs = document.querySelectorAll('div');
    for (var d = 0; d < allDivs.length; d++) {
      var bx = allDivs[d];
      if (bx.innerText && bx.innerText.indexOf('VỊ THẾ GIAO DỊCH HIỆN TẠI') !== -1 && bx.innerText.indexOf('giữ ') !== -1 && bx.children.length <= 5) {
        var rw = bx.innerText;
        var iTu = rw.indexOf('từ ');
        var iPipe = rw.indexOf('|', iTu);
        if (iTu !== -1 && iPipe !== -1) {
          var sStr = rw.slice(iTu + 3, iPipe).trim();
          var hm = sStr.split(' ').pop().split(':');
          if (hm.length === 2) {
            var now = new Date();
            var dt = new Date(now.getFullYear(), now.getMonth(), now.getDate(), Number(hm[0]), Number(hm[1]), 0);
            if (dt.getTime() > now.getTime()) dt.setDate(dt.getDate() - 1);
            var sec = Math.max(0, Math.floor((Date.now() - dt.getTime()) / 1000));
            var hh = String(Math.floor(sec / 3600)).padStart(2, '0');
            var mm = String(Math.floor((sec % 3600) / 60)).padStart(2, '0');
            var ss = String(sec % 60).padStart(2, '0');
            var newHold = 'giữ ' + hh + 'h ' + mm + 'm ' + ss + 's';
            var wk = document.createTreeWalker(bx, NodeFilter.SHOW_TEXT, null, false);
            var nd;
            while ((nd = wk.nextNode())) {
              if (nd.nodeValue && nd.nodeValue.indexOf('giữ ') !== -1) {
                var p1 = nd.nodeValue.indexOf('giữ ');
                var p2 = nd.nodeValue.indexOf(')', p1);
                if (p1 !== -1) {
                  nd.nodeValue = nd.nodeValue.slice(0, p1) + newHold + (p2 !== -1 ? nd.nodeValue.slice(p2) : '');
                }
              }
            }
          }
        }
      }
    }
  } catch (err) {}
  try{
    var activePair = "", entryPrice = 0;
    var allEls = document.querySelectorAll("div, p, b, span");
    for(var i=0; i<allEls.length; i++){
      var t = (allEls[i].innerText || "").trim();
      if(!activePair && t.indexOf("-USDT @") !== -1){
        var idx = t.indexOf("-USDT @");
        var sub = t.substring(0, idx + 5).split(" ").pop();
        var after = t.substring(idx + 7).trim().split(" ")[0].replace(/,/g, "");
        if(sub && parseFloat(after) > 0){ activePair = sub; entryPrice = parseFloat(after); break; }
      }
    }

    var livePrice = 0;
    if(activePair){
      var trs = document.querySelectorAll("tr");
      for(var j=0; j<trs.length; j++){
        var tds = trs[j].querySelectorAll("td");
        if(tds.length >= 2 && tds[0].innerText.trim() === activePair){
          livePrice = parseFloat(tds[1].innerText.replace(/,/g, "").trim());
          break;
        }
      }
    }

    var isReal = document.body.innerText.indexOf("TIỀN THẬT OKX") !== -1;
    var baseCap = 0.0, curEq = 0.0, pnlUsd = 0, pct = 0;

    for(var k=0; k<allEls.length; k++){
      var el = allEls[k];
      var txtUp = (el.innerText || "").trim().toUpperCase();
      if(txtUp === "VỐN GỐC / HIỆN TẠI" && el.nextElementSibling){
        var valBox = el.nextElementSibling;
        if(!valBox.dataset.base){
          var b = parseFloat(valBox.innerText.split("->")[0].trim());
          if(!isNaN(b) && b > 0) valBox.dataset.base = b;
        }
        baseCap = parseFloat(valBox.dataset.base) || 0.0;
        if(activePair && entryPrice > 0 && livePrice > 0){
          var rawPct = ((livePrice - entryPrice) / entryPrice) - 0.002;
          pnlUsd = baseCap * rawPct;
          pct = rawPct * 100;
          curEq = baseCap + pnlUsd;
        } else {
          var parts = valBox.innerText.split("->");
          if(parts.length > 1) curEq = parseFloat(parts[1].replace("$","").trim()) || baseCap;
        }

        var realBase = 0.00;
        var ratio = baseCap > 0 ? (curEq / baseCap) : 1.0;
        var realEq = realBase * ratio;
        var cAo = curEq >= baseCap ? "#10b981" : "#f59e0b";
        var cThuc = realEq >= realBase ? "#10b981" : "#f59e0b";

        el.style.display = "none";
        valBox.innerHTML =
          "<div style=\"display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:2px;\">" +
            "<div style=\"background:rgba(56,189,248,0.08);border:1px solid #0284c7;border-radius:8px;padding:6px;\">" +
              "<div style=\"font-size:10px;color:#38bdf8;font-weight:800;\">🧪 VÍ ẢO</div>" +
              "<div style=\"font-size:12px;font-weight:800;color:#fff;margin-top:2px;\">" + baseCap.toFixed(2) + "&rarr;<span style=\"color:" + cAo + ";\">" + curEq.toFixed(4) + "$</span></div>" +
            "</div>" +
            "<div style=\"background:rgba(16,185,129,0.08);border:1px solid #059669;border-radius:8px;padding:6px;\">" +
              "<div style=\"font-size:10px;color:#10b981;font-weight:800;\">💰 VÍ THẬT " + (isReal ? "(LIVE)" : "(4$)") + "</div>" +
              "<div style=\"font-size:12px;font-weight:800;color:#fff;margin-top:2px;\">" + realBase.toFixed(2) + "&rarr;<span style=\"color:" + cThuc + ";\">" + realEq.toFixed(4) + "$</span></div>" +
            "</div>" +
          "</div>";
      }
      if(txtUp === "TỔNG LỜI / LỖ RÒNG" && el.nextElementSibling && activePair && entryPrice > 0 && livePrice > 0){
        var sign = pnlUsd >= 0 ? "+" : "";
        var col = pnlUsd >= 0 ? "#10b981" : "#ef4444";
        el.nextElementSibling.innerHTML = "<span style=\"color:" + col + ";font-weight:800;\">" + sign + pnlUsd.toFixed(4) + "$ (" + sign + pct.toFixed(2) + "%)</span>";
      }
      if(txtUp === "TỶ LỆ THẮNG" && el.nextElementSibling && !isReal){
        el.nextElementSibling.innerHTML = "<span style=\"color:#94a3b8;font-size:13px;\">0/0 lệnh</span> <span style=\"font-size:10px;color:#64748b;\">(Chỉ tính Tiền thật)</span>";
      }
      if(txtUp.indexOf("LỊCH SỬ THỜI GIAN GIAO DỊCH") !== -1 && el.nextElementSibling && !isReal){
        el.nextElementSibling.innerHTML = "<span style=\"color:#64748b;font-size:13px;\">Chưa có lệnh tiền thật nào chốt (Chỉ ghi lịch sử Tiền thật).</span>";
      }
    }
  }catch(e){}
}
document.addEventListener("DOMContentLoaded", renderTwoWallets);
setInterval(renderTwoWallets, 1000);
setInterval(function(){
  try {
    var btns = document.querySelectorAll('#tv-btns button');
    var activeSym = 'DOGE-USDT';
    for (var b = 0; b < btns.length; b++) {
      if (btns[b].style.background && btns[b].style.background.indexOf('245') !== -1 || btns[b].style.background.indexOf('f59e0b') !== -1) {
        activeSym = btns[b].innerText.trim() + '-USDT';
      }
    }
    if (typeof setTv === 'function') setTv(activeSym);
  } catch (e) {}
}, 3000);
</script>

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
document.addEventListener("click", function(e){
  var el = e.target.closest("button");
  if(!el) return;
  var lb = (el.innerText || "").trim();
  if(lb.includes("Mô phỏng") || lb.includes("Tiền thật") || lb.includes("Bán & Dừng") || lb.includes("CHỐT LỆNH TAY")){
    var m = lb.includes("Mô phỏng") ? "sim" : (lb.includes("Tiền thật") ? "real" : (lb.includes("Bán & Dừng") ? "stop_all" : "sell_now"));
    e.preventDefault(); e.stopPropagation();
    window.angelToast("⏳ Đang xử lý...", false);
    fetch("/api/mode", {credentials:"same-origin", method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({mode:m})})
      .then(function(r){ return r.json(); })
      .then(function(j){ window.angelToast(j.msg || "✅ Xong!", !j.ok); setTimeout(function(){ location.reload(); }, 1000); })
      .catch(function(err){ window.angelToast("❌ Lỗi: " + err.message, true); });
  } else if(lb.includes("Nạp vốn") || lb.includes("Rút vốn")){
    var act = lb.includes("Nạp vốn") ? "nap" : "rut";
    var inp = document.querySelector("input");
    var val = inp ? parseFloat(inp.value) : 0;
    if(!val || val <= 0) val = parseFloat(prompt(act === "nap" ? "Nhập USDT ảo NẠP THÊM:" : "Nhập USDT ảo RÚT BỚT:", "10"));
    if(!val || isNaN(val) || val <= 0) return;
    e.preventDefault(); e.stopPropagation();
    window.angelToast("⏳ Đang cập nhật ví ảo...", false);
    fetch("/api/mode", {credentials:"same-origin", method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({mode:(act==="nap"?"nap_ao":"rut_ao"), amount:val})})
      .then(function(r){ return r.json(); })
      .then(function(j){ window.angelToast(j.msg || "✅ Xong!", !j.ok); setTimeout(function(){ location.reload(); }, 1000); })
      .catch(function(err){ window.angelToast("❌ Lỗi: " + err.message, true); });
  }
}, true);
setInterval(function(){
  try{
    document.querySelectorAll("button").forEach(function(btn){
      if(btn.innerText && btn.innerText.includes("Nạp vốn") && !btn.dataset.hooked){
        btn.dataset.hooked = "1";
        var rutBtn = document.createElement("button");
        rutBtn.innerText = "- Rút vốn";
        rutBtn.style.cssText = "background:#f59e0b;color:#0f172a;border:none;padding:6px 10px;border-radius:8px;font-weight:800;font-size:12px;cursor:pointer;margin-left:4px;";
        btn.parentNode.insertBefore(rutBtn, btn.nextSibling);
      }
    });

  }catch(e){}
}, 1500);
</script>

<div id="angel-mode-bar" class="box" style="margin:10px 0;padding:10px">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
    <div class="lbl" style="margin:0">CHẾ ĐỘ VẬN HÀNH BOT</div>
    <div id="mode-badge" style="font-size:11px;font-weight:bold;color:#38bdf8">Đang tải...</div>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px">
    <button id="btn-sim" onclick="setBotMode(sim)" style="background:#0284c7;color:#fff;border:none;border-radius:7px;padding:9px 4px;font-size:11px;font-weight:bold;cursor:pointer">🧪 Mô phỏng</button>
    <button id="btn-real" onclick="setBotMode(real)" style="background:#1e293b;color:#10b981;border:1px solid #10b981;border-radius:7px;padding:9px 4px;font-size:11px;font-weight:bold;cursor:pointer">💰 Tiền thật</button>
    <button id="btn-stop" onclick="setBotMode(stop_all)" style="background:#991b1b;color:#fff;border:none;border-radius:7px;padding:9px 4px;font-size:11px;font-weight:bold;cursor:pointer">🛑 Bán & Dừng</button>
  </div>
</div>
<div id="angel-chart-box" class="box" style="margin:12px 0">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
    <div class="lbl" style="margin:0">
<style>
  div:has(> #okx-pro-box) {
    display: flex !important;
    flex-direction: column !important;
    align-items: stretch !important;
    width: 100% !important;
    height: auto !important;
    min-height: unset !important;
  }
  div:has(> #okx-pro-box) > *:not(#okx-pro-box) {
    width: 100% !important;
    margin-bottom: 6px !important;
  }
  
  div:has(> #okx-pro-box),
  div:has(> div > #okx-pro-box),
  div:has(> div > div > #okx-pro-box) {
    height: auto !important;
    min-height: 0 !important;
    max-height: none !important;
    padding-bottom: 8px !important;
    margin-bottom: 10px !important;
  }

  
  div:has(> button):has(input[placeholder*="USDT"]) {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 6px !important;
  }

  #okx-pro-box {
    width: 100% !important;
    max-width: 100% !important;
    margin: 0 !important;
  }
  div:has(> div > #okx-pro-box) {
    height: auto !important;
    min-height: unset !important;
  }
  #okx-pro-box { display: block !important; visibility: visible !important; opacity: 1 !important; }
</style>
BIỂU ĐỒ NẾN THỊ TRƯỜNG OKX (15M)<div id="okx-safe-slot"></div><script>(function(){const sl=document.getElementById("okx-safe-slot");if(sl){sl.outerHTML=decodeURIComponent(escape(atob("CjxkaXYgaWQ9Im9reC1wcm8tYm94IiBzdHlsZT0id2lkdGg6MTAwJTtiYWNrZ3JvdW5kOiMwYjExMjA7Ym9yZGVyOjFweCBzb2xpZCAjMWUyOTNiO2JvcmRlci1yYWRpdXM6MTBweDtwYWRkaW5nOjEwcHg7bWFyZ2luLXRvcDo4cHg7Ym94LXNpemluZzpib3JkZXItYm94OyI+CiAgPGRpdiBzdHlsZT0iZGlzcGxheTpmbGV4O2p1c3RpZnktY29udGVudDpzcGFjZS1iZXR3ZWVuO2FsaWduLWl0ZW1zOmNlbnRlcjttYXJnaW4tYm90dG9tOjhweDtmbGV4LXdyYXA6d3JhcDtnYXA6NnB4OyI+CiAgICA8ZGl2PgogICAgICA8c3BhbiBpZD0icC1zeW0iIHN0eWxlPSJmb250LXdlaWdodDo3MDA7Y29sb3I6I2Y4ZmFmYztmb250LXNpemU6MTRweDsiPkJUQy1VU0RUPC9zcGFuPgogICAgICA8c3BhbiBzdHlsZT0iY29sb3I6IzY0NzQ4Yjtmb250LXNpemU6MTJweDttYXJnaW46MCA0cHg7Ij7igKIgT0tYIExJVkU8L3NwYW4+CiAgICAgIDxzcGFuIGlkPSJwLXByaWNlIiBzdHlsZT0iZm9udC13ZWlnaHQ6NzAwO2NvbG9yOiMxMGI5ODE7Zm9udC1zaXplOjE1cHg7Ij4tLTwvc3Bhbj4KICAgIDwvZGl2PgogICAgPHNwYW4gc3R5bGU9ImJhY2tncm91bmQ6IzA2NGUzYjtjb2xvcjojMzRkMzk5O3BhZGRpbmc6MnB4IDhweDtib3JkZXItcmFkaXVzOjk5OXB4O2ZvbnQtc2l6ZToxMHB4O2ZvbnQtd2VpZ2h0OjYwMDsiPuKXjyBLSOG7mlAgMTAwJSBNQSBUUuG6rE48L3NwYW4+CiAgPC9kaXY+CiAgPGRpdiBzdHlsZT0iZGlzcGxheTpmbGV4O2dhcDo2cHg7bWFyZ2luLWJvdHRvbTo4cHg7ZmxleC13cmFwOndyYXA7Ij4KICAgIDxidXR0b24gdHlwZT0iYnV0dG9uIiBvbmNsaWNrPSJ3aW5kb3cuc2V0UENvaW4oJ0JUQy1VU0RUJywgdGhpcykiIGNsYXNzPSJwYy1idG4iIHN0eWxlPSJiYWNrZ3JvdW5kOiNmNTllMGI7Y29sb3I6IzBmMTcyYTtib3JkZXI6bm9uZTtib3JkZXItcmFkaXVzOjVweDtwYWRkaW5nOjRweCAxMHB4O2ZvbnQtd2VpZ2h0OjcwMDtmb250LXNpemU6MTFweDtjdXJzb3I6cG9pbnRlcjsiPkJUQzwvYnV0dG9uPgogICAgPGJ1dHRvbiB0eXBlPSJidXR0b24iIG9uY2xpY2s9IndpbmRvdy5zZXRQQ29pbignRVRILVVTRFQnLCB0aGlzKSIgY2xhc3M9InBjLWJ0biIgc3R5bGU9ImJhY2tncm91bmQ6IzFlMjkzYjtjb2xvcjojY2JkNWUxO2JvcmRlcjpub25lO2JvcmRlci1yYWRpdXM6NXB4O3BhZGRpbmc6NHB4IDEwcHg7Zm9udC13ZWlnaHQ6NzAwO2ZvbnQtc2l6ZToxMXB4O2N1cnNvcjpwb2ludGVyOyI+RVRIPC9idXR0b24+CiAgICA8YnV0dG9uIHR5cGU9ImJ1dHRvbiIgb25jbGljaz0id2luZG93LnNldFBDb2luKCdTT0wtVVNEVCcsIHRoaXMpIiBjbGFzcz0icGMtYnRuIiBzdHlsZT0iYmFja2dyb3VuZDojMWUyOTNiO2NvbG9yOiNjYmQ1ZTE7Ym9yZGVyOm5vbmU7Ym9yZGVyLXJhZGl1czo1cHg7cGFkZGluZzo0cHggMTBweDtmb250LXdlaWdodDo3MDA7Zm9udC1zaXplOjExcHg7Y3Vyc29yOnBvaW50ZXI7Ij5TT0w8L2J1dHRvbj4KICAgIDxidXR0b24gdHlwZT0iYnV0dG9uIiBvbmNsaWNrPSJ3aW5kb3cuc2V0UENvaW4oJ1NVSS1VU0RUJywgdGhpcykiIGNsYXNzPSJwYy1idG4iIHN0eWxlPSJiYWNrZ3JvdW5kOiMxZTI5M2I7Y29sb3I6I2NiZDVlMTtib3JkZXI6bm9uZTtib3JkZXItcmFkaXVzOjVweDtwYWRkaW5nOjRweCAxMHB4O2ZvbnQtd2VpZ2h0OjcwMDtmb250LXNpemU6MTFweDtjdXJzb3I6cG9pbnRlcjsiPlNVSTwvYnV0dG9uPgogICAgPGJ1dHRvbiB0eXBlPSJidXR0b24iIG9uY2xpY2s9IndpbmRvdy5zZXRQQ29pbignRE9HRS1VU0RUJywgdGhpcykiIGNsYXNzPSJwYy1idG4iIHN0eWxlPSJiYWNrZ3JvdW5kOiMxZTI5M2I7Y29sb3I6I2NiZDVlMTtib3JkZXI6bm9uZTtib3JkZXItcmFkaXVzOjVweDtwYWRkaW5nOjRweCAxMHB4O2ZvbnQtd2VpZ2h0OjcwMDtmb250LXNpemU6MTFweDtjdXJzb3I6cG9pbnRlcjsiPkRPR0U8L2J1dHRvbj4KICA8L2Rpdj4KICA8ZGl2IHN0eWxlPSJ3aWR0aDoxMDAlO2hlaWdodDozNzBweDtib3JkZXItcmFkaXVzOjhweDtvdmVyZmxvdzpoaWRkZW47Ym9yZGVyOjFweCBzb2xpZCAjMWUyOTNiOyI+CiAgICA8aWZyYW1lIGlkPSJwLXR2LWlmciIgc3JjPSJodHRwczovL3MudHJhZGluZ3ZpZXcuY29tL3dpZGdldGVtYmVkLz9zeW1ib2w9T0tYJTNBQlRDVVNEVCZpbnRlcnZhbD0xNSZ0aGVtZT1kYXJrJnN0eWxlPTEmbG9jYWxlPXZpX1ZOJmVuYWJsZV9wdWJsaXNoaW5nPWZhbHNlJmhpZGVfdG9wX3Rvb2xiYXI9ZmFsc2UmaGlkZV9sZWdlbmQ9ZmFsc2Umc2F2ZV9pbWFnZT10cnVlJnN0dWRpZXM9JTVCJTIyTUFTaW1wbGUlNDB0di1iYXNpY3N0dWRpZXMlMjIlNUQiIHN0eWxlPSJ3aWR0aDoxMDAlO2hlaWdodDoxMDAlO2JvcmRlcjpub25lO2Rpc3BsYXk6YmxvY2s7Ij48L2lmcmFtZT4KICA8L2Rpdj4KICA8ZGl2IHN0eWxlPSJtYXJnaW4tdG9wOjEwcHg7cGFkZGluZy10b3A6MTBweDtib3JkZXItdG9wOjFweCBzb2xpZCAjMWUyOTNiOyI+CiAgICA8ZGl2IHN0eWxlPSJkaXNwbGF5OmZsZXg7anVzdGlmeS1jb250ZW50OnNwYWNlLWJldHdlZW47YWxpZ24taXRlbXM6Y2VudGVyO21hcmdpbi1ib3R0b206OHB4OyI+CiAgICAgIDxzcGFuIGlkPSJwLXJlcC10IiBzdHlsZT0iZm9udC1zaXplOjExcHg7Zm9udC13ZWlnaHQ6NzAwO2NvbG9yOiM5NGEzYjg7Ij5Cw4FPIEPDgU8gQ0hJIFRJ4bq+VCBTw4BOIE9LWCDigKIgQlRDLVVTRFQ8L3NwYW4+CiAgICAgIDxzcGFuIGlkPSJwLXBjdCIgc3R5bGU9ImZvbnQtc2l6ZToxMnB4O2ZvbnQtd2VpZ2h0OjcwMDtjb2xvcjojMTBiOTgxOyI+LS0lPC9zcGFuPgogICAgPC9kaXY+CiAgICA8ZGl2IHN0eWxlPSJkaXNwbGF5OmdyaWQ7Z3JpZC10ZW1wbGF0ZS1jb2x1bW5zOnJlcGVhdCgyLDFmcik7Z2FwOjZweDtmb250LXNpemU6MTFweDsiPgogICAgICA8ZGl2IHN0eWxlPSJiYWNrZ3JvdW5kOiMwZjE3MmE7cGFkZGluZzo2cHggOHB4O2JvcmRlci1yYWRpdXM6NnB4O2JvcmRlcjoxcHggc29saWQgIzFlMjkzYjsiPjxkaXYgc3R5bGU9ImNvbG9yOiM2NDc0OGI7Zm9udC1zaXplOjEwcHg7Ij5DYW8gbmjhuqV0IDI0aDwvZGl2PjxkaXYgaWQ9InAtaGlnaCIgc3R5bGU9ImNvbG9yOiNmOGZhZmM7Zm9udC13ZWlnaHQ6NzAwO21hcmdpbi10b3A6MnB4OyI+LS08L2Rpdj48L2Rpdj4KICAgICAgPGRpdiBzdHlsZT0iYmFja2dyb3VuZDojMGYxNzJhO3BhZGRpbmc6NnB4IDhweDtib3JkZXItcmFkaXVzOjZweDtib3JkZXI6MXB4IHNvbGlkICMxZTI5M2I7Ij48ZGl2IHN0eWxlPSJjb2xvcjojNjQ3NDhiO2ZvbnQtc2l6ZToxMHB4OyI+VGjhuqVwIG5o4bqldCAyNGg8L2Rpdj48ZGl2IGlkPSJwLWxvdyIgc3R5bGU9ImNvbG9yOiNmOGZhZmM7Zm9udC13ZWlnaHQ6NzAwO21hcmdpbi10b3A6MnB4OyI+LS08L2Rpdj48L2Rpdj4KICAgICAgPGRpdiBzdHlsZT0iYmFja2dyb3VuZDojMGYxNzJhO3BhZGRpbmc6NnB4IDhweDtib3JkZXItcmFkaXVzOjZweDtib3JkZXI6MXB4IHNvbGlkICMxZTI5M2I7Ij48ZGl2IHN0eWxlPSJjb2xvcjojNjQ3NDhiO2ZvbnQtc2l6ZToxMHB4OyI+R2nDoSBN4bufIDI0aDwvZGl2PjxkaXYgaWQ9InAtb3BlbiIgc3R5bGU9ImNvbG9yOiNjYmQ1ZTE7Zm9udC13ZWlnaHQ6NzAwO21hcmdpbi10b3A6MnB4OyI+LS08L2Rpdj48L2Rpdj4KICAgICAgPGRpdiBzdHlsZT0iYmFja2dyb3VuZDojMGYxNzJhO3BhZGRpbmc6NnB4IDhweDtib3JkZXItcmFkaXVzOjZweDtib3JkZXI6MXB4IHNvbGlkICMxZTI5M2I7Ij48ZGl2IHN0eWxlPSJjb2xvcjojNjQ3NDhiO2ZvbnQtc2l6ZToxMHB4OyI+TXVhIHThu5F0IChCaWQpPC9kaXY+PGRpdiBpZD0icC1iaWQiIHN0eWxlPSJjb2xvcjojMTBiOTgxO2ZvbnQtd2VpZ2h0OjcwMDttYXJnaW4tdG9wOjJweDsiPi0tPC9kaXY+PC9kaXY+CiAgICAgIDxkaXYgc3R5bGU9ImJhY2tncm91bmQ6IzBmMTcyYTtwYWRkaW5nOjZweCA4cHg7Ym9yZGVyLXJhZGl1czo2cHg7Ym9yZGVyOjFweCBzb2xpZCAjMWUyOTNiOyI+PGRpdiBzdHlsZT0iY29sb3I6IzY0NzQ4Yjtmb250LXNpemU6MTBweDsiPkLDoW4gdOG7kXQgKEFzayk8L2Rpdj48ZGl2IGlkPSJwLWFzayIgc3R5bGU9ImNvbG9yOiNlZjQ0NDQ7Zm9udC13ZWlnaHQ6NzAwO21hcmdpbi10b3A6MnB4OyI+LS08L2Rpdj48L2Rpdj4KICAgICAgPGRpdiBzdHlsZT0iYmFja2dyb3VuZDojMGYxNzJhO3BhZGRpbmc6NnB4IDhweDtib3JkZXItcmFkaXVzOjZweDtib3JkZXI6MXB4IHNvbGlkICMxZTI5M2I7Ij48ZGl2IHN0eWxlPSJjb2xvcjojNjQ3NDhiO2ZvbnQtc2l6ZToxMHB4OyI+S0wgMjRoIChVU0RUKTwvZGl2PjxkaXYgaWQ9InAtdm9sIiBzdHlsZT0iY29sb3I6IzM4YmRmODtmb250LXdlaWdodDo3MDA7bWFyZ2luLXRvcDoycHg7Ij4tLTwvZGl2PjwvZGl2PjxkaXYgc3R5bGU9ImJhY2tncm91bmQ6IzBmMTcyYTtwYWRkaW5nOjZweCA4cHg7Ym9yZGVyLXJhZGl1czo2cHg7Ym9yZGVyOjFweCBzb2xpZCAjMWUyOTNiOyI+PGRpdiBzdHlsZT0iY29sb3I6IzY0NzQ4Yjtmb250LXNpemU6MTBweDsiPktMIDI0aCAoQ29pbik8L2Rpdj48ZGl2IGlkPSJwLXZvbGMiIHN0eWxlPSJjb2xvcjojYTc4YmZhO2ZvbnQtd2VpZ2h0OjcwMDttYXJnaW4tdG9wOjJweDsiPi0tPC9kaXY+PC9kaXY+PGRpdiBzdHlsZT0iYmFja2dyb3VuZDojMGYxNzJhO3BhZGRpbmc6NnB4IDhweDtib3JkZXItcmFkaXVzOjZweDtib3JkZXI6MXB4IHNvbGlkICMxZTI5M2I7Ij48ZGl2IHN0eWxlPSJjb2xvcjojNjQ3NDhiO2ZvbnQtc2l6ZToxMHB4OyI+QmnDqm4gxJHhu5kgMjRoICgkKTwvZGl2PjxkaXYgaWQ9InAtZGlmZiIgc3R5bGU9ImNvbG9yOiNmYmJmMjQ7Zm9udC13ZWlnaHQ6NzAwO21hcmdpbi10b3A6MnB4OyI+LS08L2Rpdj48L2Rpdj4KICAgIDwvZGl2PgogIDwvZGl2Pgo8L2Rpdj4K")));eval(decodeURIComponent(escape(atob("CndpbmRvdy5fcFN5bSA9ICJCVEMtVVNEVCI7CmNvbnN0IGZtdFAgPSBuID0+ICtuIDwgMSA/ICgrbikudG9GaXhlZCg1KSA6ICgrbikudG9Mb2NhbGVTdHJpbmcoImVuLVVTIiwge21pbmltdW1GcmFjdGlvbkRpZ2l0czoyLCBtYXhpbXVtRnJhY3Rpb25EaWdpdHM6Mn0pOwp3aW5kb3cuc2V0UENvaW4gPSBmdW5jdGlvbihzeW0sIGJ0bikgewogIHdpbmRvdy5fcFN5bSA9IHN5bTsKICBkb2N1bWVudC5xdWVyeVNlbGVjdG9yQWxsKCIucGMtYnRuIikuZm9yRWFjaChiID0+IHsgYi5zdHlsZS5iYWNrZ3JvdW5kPSIjMWUyOTNiIjsgYi5zdHlsZS5jb2xvcj0iI2NiZDVlMSI7IH0pOwogIGlmIChidG4pIHsgYnRuLnN0eWxlLmJhY2tncm91bmQ9IiNmNTllMGIiOyBidG4uc3R5bGUuY29sb3I9IiMwZjE3MmEiOyB9CiAgZG9jdW1lbnQuZ2V0RWxlbWVudEJ5SWQoInAtc3ltIikuaW5uZXJUZXh0ID0gc3ltOwogIGRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCJwLXJlcC10IikuaW5uZXJUZXh0ID0gIkLDgU8gQ8OBTyBDSEkgVEnhur5UIFPDgE4gT0tYIOKAoiAiICsgc3ltOwogIGNvbnN0IGlmciA9IGRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCJwLXR2LWlmciIpOwogIGlmIChpZnIpIGlmci5zcmMgPSBhdG9iKCJhSFIwY0hNNkx5OXpMblJ5WVdScGJtZDJhV1YzTG1OdmJTOTNhV1JuWlhSbGJXSmxaQzgvYzNsdFltOXNQUT09IikgKyAiT0tYJTNBIiArIHN5bS5yZXBsYWNlKCItIiwiIikgKyAiJmludGVydmFsPTE1JnRoZW1lPWRhcmsmc3R5bGU9MSZsb2NhbGU9dmlfVk4mZW5hYmxlX3B1Ymxpc2hpbmc9ZmFsc2UmaGlkZV90b3BfdG9vbGJhcj1mYWxzZSZoaWRlX2xlZ2VuZD1mYWxzZSZzYXZlX2ltYWdlPXRydWUmc3R1ZGllcz0lNUIlMjJNQVNpbXBsZSU0MHR2LWJhc2ljc3R1ZGllcyUyMiU1RCI7CiAgbG9hZFBPa3goKTsKfTsKYXN5bmMgZnVuY3Rpb24gbG9hZFBPa3goKSB7CiAgdHJ5IHsKICAgIGNvbnN0IHIgPSBhd2FpdCBmZXRjaChhdG9iKCJhSFIwY0hNNkx5OTNkM2N1YjJ0NExtTnZiUzloY0drdmRqVXZiV0Z5YTJWMEwzUnBZMnRsY2o5cGJuTjBTV1E5IikgKyB3aW5kb3cuX3BTeW0pOwogICAgY29uc3QgaiA9IGF3YWl0IHIuanNvbigpOwogICAgaWYgKCFqLmRhdGEgfHwgIWouZGF0YVswXSkgcmV0dXJuOwogICAgY29uc3QgZCA9IGouZGF0YVswXTsKICAgIGNvbnN0IGxhc3QgPSArZC5sYXN0LCBvcGVuID0gK2Qub3BlbjI0aCwgcGN0ID0gb3BlbiA+IDAgPyAoKGxhc3QgLSBvcGVuKS9vcGVuKSoxMDAgOiAwOwogICAgY29uc3QgcEVsID0gZG9jdW1lbnQuZ2V0RWxlbWVudEJ5SWQoInAtcHJpY2UiKTsKICAgIHBFbC5pbm5lclRleHQgPSBmbXRQKGxhc3QpOwoKICAgIGRvY3VtZW50LnF1ZXJ5U2VsZWN0b3JBbGwoInRhYmxlIHRyIikuZm9yRWFjaCh0ciA9PiB7CiAgICAgIGNvbnN0IHRkcyA9IHRyLnF1ZXJ5U2VsZWN0b3JBbGwoInRkIik7CiAgICAgIGlmICh0ZHMubGVuZ3RoID49IDIgJiYgdGRzWzBdLmlubmVyVGV4dC50cmltKCkgPT09IHdpbmRvdy5fcFN5bSkgewogICAgICAgIHRkc1sxXS5pbm5lclRleHQgPSBmbXRQKGxhc3QpOwogICAgICB9CiAgICB9KTsKICAgICBwRWwuc3R5bGUuY29sb3IgPSBwY3QgPj0gMCA/ICIjMTBiOTgxIiA6ICIjZWY0NDQ0IjsKICAgIGNvbnN0IHBjdEVsID0gZG9jdW1lbnQuZ2V0RWxlbWVudEJ5SWQoInAtcGN0Iik7CiAgICBwY3RFbC5pbm5lclRleHQgPSAocGN0ID49IDAgPyAiKyIgOiAiIikgKyBwY3QudG9GaXhlZCgyKSArICIlIjsgcGN0RWwuc3R5bGUuY29sb3IgPSBwY3QgPj0gMCA/ICIjMTBiOTgxIiA6ICIjZWY0NDQ0IjsKICAgIGRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCJwLWhpZ2giKS5pbm5lclRleHQgPSBmbXRQKGQuaGlnaDI0aCk7CiAgICBkb2N1bWVudC5nZXRFbGVtZW50QnlJZCgicC1sb3ciKS5pbm5lclRleHQgPSBmbXRQKGQubG93MjRoKTsKICAgIGRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCJwLW9wZW4iKS5pbm5lclRleHQgPSBmbXRQKG9wZW4pOwogICAgZG9jdW1lbnQuZ2V0RWxlbWVudEJ5SWQoInAtYmlkIikuaW5uZXJUZXh0ID0gZm10UChkLmJpZFB4KTsKICAgIGRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCJwLWFzayIpLmlubmVyVGV4dCA9IGZtdFAoZC5hc2tQeCk7CiAgICBkb2N1bWVudC5nZXRFbGVtZW50QnlJZCgicC12b2wiKS5pbm5lclRleHQgPSAoK2Qudm9sQ2N5MjRoIC8gMWU2KS50b0ZpeGVkKDEpICsgIk0kIjsgY29uc3QgdmM9ZG9jdW1lbnQuZ2V0RWxlbWVudEJ5SWQoInAtdm9sYyIpOyBpZih2YykgdmMuaW5uZXJUZXh0PU1hdGgucm91bmQoK2Qudm9sMjRoKS50b0xvY2FsZVN0cmluZygiZW4tVVMiKSsiICIrd2luZG93Ll9wU3ltLnNwbGl0KCItIilbMF07IGNvbnN0IGRmPWRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCJwLWRpZmYiKTsgaWYoZGYpe2NvbnN0IHY9bGFzdC1vcGVuOyBkZi5pbm5lclRleHQ9KHY+PTA/IisiOiIiKStmbXRQKHYpKyIkIjsgZGYuc3R5bGUuY29sb3I9dj49MD8iIzEwYjk4MSI6IiNlZjQ0NDQiO30KICB9IGNhdGNoIChlKSB7fQp9CnNldFRpbWVvdXQoKCkgPT4gewogIGNvbnN0IGJveCA9IGRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCJva3gtcHJvLWJveCIpOwogIGlmIChib3ggJiYgYm94LnBhcmVudEVsZW1lbnQgJiYgYm94LnBhcmVudEVsZW1lbnQucGFyZW50RWxlbWVudCkgewogICAgY29uc3QgdG9wUm93ID0gYm94LnBhcmVudEVsZW1lbnQ7CiAgICBjb25zdCBjYXJkID0gdG9wUm93LnBhcmVudEVsZW1lbnQ7CiAgICBBcnJheS5mcm9tKHRvcFJvdy5jaGlsZHJlbikuZm9yRWFjaCgoY2gsIGlkeCkgPT4geyBpZiAoaWR4ID4gMCkgY2guc3R5bGUuZGlzcGxheSA9ICJub25lIjsgfSk7CiAgICBjYXJkLmluc2VydEJlZm9yZShib3gsIHRvcFJvdy5uZXh0U2libGluZyk7CiAgICBBcnJheS5mcm9tKGNhcmQuY2hpbGRyZW4pLmZvckVhY2goY2ggPT4geyBpZiAoY2ggIT09IHRvcFJvdyAmJiBjaCAhPT0gYm94KSBjaC5yZW1vdmUoKTsgfSk7CiAgICBjYXJkLnN0eWxlLmhlaWdodCA9ICJhdXRvIjsgY2FyZC5zdHlsZS5taW5IZWlnaHQgPSAidW5zZXQiOyBjYXJkLnN0eWxlLnBhZGRpbmdCb3R0b20gPSAiMTBweCI7IGxldCBwRWw9Y2FyZC5wYXJlbnRFbGVtZW50OyBmb3IobGV0IGk9MDtpPDMmJnBFbDtpKyspe3BFbC5zdHlsZS5oZWlnaHQ9ImF1dG8iO3BFbC5zdHlsZS5taW5IZWlnaHQ9InVuc2V0IjtwRWw9cEVsLnBhcmVudEVsZW1lbnQ7fQogIH0KfSwgNjApOwpsb2FkUE9reCgpOwpzZXRJbnRlcnZhbChsb2FkUE9reCwgMjAwMCk7CgoKc2V0VGltZW91dCgoKSA9PiB7CiAgY29uc3QgcHJvID0gZG9jdW1lbnQuZ2V0RWxlbWVudEJ5SWQoIm9reC1wcm8tYm94Iik7CiAgaWYgKCFwcm8pIHJldHVybjsKICBsZXQgY3VyID0gcHJvLnBhcmVudEVsZW1lbnQ7CiAgZm9yIChsZXQgaSA9IDA7IGkgPCA1ICYmIGN1cjsgaSsrKSB7CiAgICBjdXIuc3R5bGUuaGVpZ2h0ID0gImF1dG8iOwogICAgY3VyLnN0eWxlLm1pbkhlaWdodCA9ICIwcHgiOwogICAgY3VyLnN0eWxlLm1heEhlaWdodCA9ICJub25lIjsKICAgIGN1ci5zdHlsZS5wYWRkaW5nQm90dG9tID0gIjZweCI7CiAgICBjdXIuc3R5bGUubWFyZ2luQm90dG9tID0gIjhweCI7CiAgICBjdXIgPSBjdXIucGFyZW50RWxlbWVudDsKICB9CiAgLy8gWMOzYSBjw6FjIHRo4bq7IGRpdiBy4buXbmcgaG/hurdjIHRo4bq7IHNwYWNlciBu4bqxbSBuZ2F5IHNhdSBraOG7kWkgY2jhu6lhIGJp4buDdSDEkeG7kwogIGxldCBib3hDYXJkID0gcHJvLnBhcmVudEVsZW1lbnQ7CiAgaWYgKGJveENhcmQgJiYgYm94Q2FyZC5uZXh0RWxlbWVudFNpYmxpbmcgJiYgYm94Q2FyZC5uZXh0RWxlbWVudFNpYmxpbmcuaW5uZXJUZXh0LnRyaW0oKSA9PT0gIiIpIHsKICAgIGJveENhcmQubmV4dEVsZW1lbnRTaWJsaW5nLnJlbW92ZSgpOwogIH0KfSwgMjAwKTsK"))));}})();</script>

<style>
  div:has(> #okx-native-box) {
    display: flex !important;
    flex-direction: column !important;
    align-items: stretch !important;
    height: auto !important;
    min-height: unset !important;
    padding-bottom: 10px !important;
  }
  /* Đưa 5 nút BTC ETH SOL SUI DOGE lên góc trên cùng hàng tiêu đề */
  div:has(> #okx-native-box) > div:first-child {
    order: 1 !important;
    width: 100% !important;
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
  }
  div:has(> #okx-native-box) > div:not(#okx-native-box):not(:first-child) {
    order: 2 !important;
    align-self: flex-end !important;
    margin-top: -24px !important;
    margin-bottom: 6px !important;
  }
  #okx-native-box {
    order: 3 !important;
    width: 100% !important;
    box-sizing: border-box !important;
    margin: 4px 0 0 0 !important;
  }
  /* Ẩn sạch toàn bộ phần trống thừa nằm sau biểu đồ */
  #okx-native-box ~ div, #okx-native-box ~ canvas, #okx-native-box ~ svg {
    display: none !important;
  }
</style>

<script>
(function() {
  window.activeChartCoin = "BTC-USDT";
  const container = document.getElementById("okx-lw-chart");
  if (!container || typeof LightweightCharts === "undefined") return;

  const chart = LightweightCharts.createChart(container, {
    width: container.clientWidth,
    height: 310,
    layout: { background: { color: "#0b1120" }, textColor: "#94a3b8" },
    grid: { vertLines: { color: "#1e293b" }, horzLines: { color: "#1e293b" } },
    timeScale: { timeVisible: true, secondsVisible: false, borderColor: "#1e293b" },
    rightPriceScale: { borderColor: "#1e293b" }
  });

  const candleSeries = chart.addCandlestickSeries({
    upColor: "#10b981", downColor: "#ef4444",
    borderDownColor: "#ef4444", borderUpColor: "#10b981",
    wickDownColor: "#ef4444", wickUpColor: "#10b981"
  });

  let lastCandle = null;

  async function loadOkxCandles(instId) {
    window.activeChartCoin = instId;
    document.getElementById("okx-chart-sym").innerText = instId;
    try {
      const r = await fetch("https://www.okx.com/api/v5/market/candles?instId=" + instId + "&bar=15m&limit=80");
      const j = await r.json();
      if (!j.data) return;
      const bars = j.data.reverse().map(d => ({
        time: Math.floor(parseInt(d[0]) / 1000) + 7 * 3600,
        open: parseFloat(d[1]),
        high: parseFloat(d[2]),
        low: parseFloat(d[3]),
        close: parseFloat(d[4])
      }));
      candleSeries.setData(bars);
      lastCandle = bars[bars.length - 1];
      if (lastCandle) {
        document.getElementById("okx-chart-live-price").innerText = lastCandle.close < 1 ? lastCandle.close.toFixed(5) : lastCandle.close.toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
      }
      chart.timeScale().fitContent();
    } catch (e) {}
  }

  // Hàm nhận giá live từ WebSocket OKX để cập nhật cây nến cuối cùng trùng 100% với bảng Ma trận
  window.updateOkxNativeChart = function(instId, price) {
    if (instId !== window.activeChartCoin || !lastCandle) return;
    const priceEl = document.getElementById("okx-chart-live-price");
    if (priceEl) {
      priceEl.style.color = price >= lastCandle.open ? "#10b981" : "#ef4444";
      priceEl.innerText = price < 1 ? price.toFixed(5) : price.toLocaleString("en-US", {minimumFractionDigits: 2, maximumFractionDigits: 2});
    }
    lastCandle.close = price;
    if (price > lastCandle.high) lastCandle.high = price;
    if (price < lastCandle.low) lastCandle.low = price;
    candleSeries.update(lastCandle);
  };

  window.switchOkxCoin = function(sym, el) { document.querySelectorAll(".okx-cbtn").forEach(b => { b.style.background="#1e293b"; b.style.color="#cbd5e1"; }); if(el){ el.style.background="#f59e0b"; el.style.color="#0f172a"; } loadOkxCandles(sym); }; loadOkxCandles("BTC-USDT");

  setTimeout(() => {
    const lw = document.getElementById("okx-lw-chart");
    const box = document.getElementById("okx-native-box");
    if (!lw || !box) return;

    // Thanh chọn khung thời gian 1m - 1D + nút Phóng to
    const tfBar = document.createElement("div");
    tfBar.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;padding-bottom:6px;border-bottom:1px solid #1e293b;font-size:11px;";
    tfBar.innerHTML = '<div>' + ["1m","5m","15m","1H","4H","1D"].map(t => '<button type="button" data-tf="'+t+'" style="background:'+(t==="15m"?"#334155":"transparent")+';color:'+(t==="15m"?"#fff":"#94a3b8")+';border:none;border-radius:4px;padding:2px 6px;margin-right:3px;font-weight:700;cursor:pointer;">'+t+'</button>').join("") + '</div><button type="button" id="okx-fs-btn" style="background:#1e293b;color:#e2e8f0;border:1px solid #334155;border-radius:4px;padding:2px 7px;cursor:pointer;">⛶</button>';
    // TradingView đã có sẵn thanh công cụ đầy đủ

    tfBar.querySelectorAll("button[data-tf]").forEach(btn => {
      btn.onclick = async () => {
        const tf = btn.getAttribute("data-tf");
        tfBar.querySelectorAll("button[data-tf]").forEach(b => { b.style.background="transparent"; b.style.color="#94a3b8"; });
        btn.style.background="#334155"; btn.style.color="#fff";
        const r = await fetch("https://" + "www." + "okx." + "com/api/v5/market/candles?instId=" + (window.activeChartCoin || "BTC-USDT") + "&bar=" + tf + "&limit=100");
        const j = await r.json();
        if (j.data && typeof candleSeries !== "undefined") {
          const bars = j.data.reverse().map(d => ({ time: Math.floor(parseInt(d[0])/1000)+7*3600, open: +d[1], high: +d[2], low: +d[3], close: +d[4] }));
          candleSeries.setData(bars);
          chart.timeScale().fitContent();
        }
      };
    });

    document.getElementById("okx-fs-btn").onclick = () => {
      const isF = box.style.position === "fixed";
      box.style.position = isF ? "relative" : "fixed";
      box.style.inset = isF ? "auto" : "0";
      box.style.zIndex = isF ? "1" : "9999";
      lw.style.height = isF ? "310px" : (window.innerHeight - 210) + "px";
      chart.applyOptions({ width: lw.clientWidth, height: lw.clientHeight });
    };

    // Bảng Báo cáo chi tiết 24h trực tiếp từ sàn OKX ngay dưới biểu đồ
    const rep = document.createElement("div");
    rep.style.cssText = "margin-top:8px;padding-top:8px;border-top:1px solid #1e293b;display:grid;grid-template-columns:repeat(2,1fr);gap:6px;font-size:11px;";
    rep.innerHTML = [
      ["Cao 24h", "okx-r-high", "#f8fafc"],
      ["Thấp 24h", "okx-r-low", "#f8fafc"],
      ["Biến động 24h", "okx-r-pct", "#10b981"],
      ["Mua tốt (Bid)", "okx-r-bid", "#10b981"],
      ["Bán tốt (Ask)", "okx-r-ask", "#ef4444"],
      ["KL 24h (USDT)", "okx-r-vol", "#38bdf8"]
    ].map(x => '<div style="background:#0f172a;padding:6px;border-radius:6px;border:1px solid #1e293b;"><div style="color:#64748b;font-size:10px;">'+x[0]+'</div><div id="'+x[1]+'" style="color:'+x[2]+';font-weight:700;margin-top:2px;">--</div></div>').join("");
    box.appendChild(rep);

    async function upRep() {
      try {
        const sym = window.activeChartCoin || "BTC-USDT";
        const r = await fetch("https://" + "www." + "okx." + "com/api/v5/market/ticker?instId=" + sym);
        const j = await r.json();
        if (!j.data || !j.data[0]) return;
        const d = j.data[0];
        const f = n => +n < 1 ? (+n).toFixed(5) : (+n).toLocaleString("en-US", {minimumFractionDigits:2, maximumFractionDigits:2});
        const pct = ((+d.last - +d.open24h) / +d.open24h) * 100;
        document.getElementById("okx-r-high").innerText = f(d.high24h);
        document.getElementById("okx-r-low").innerText = f(d.low24h);
        const pEl = document.getElementById("okx-r-pct");
        pEl.innerText = (pct >= 0 ? "+" : "") + pct.toFixed(2) + "%";
        pEl.style.color = pct >= 0 ? "#10b981" : "#ef4444";
        document.getElementById("okx-r-bid").innerText = f(d.bidPx);
        document.getElementById("okx-r-ask").innerText = f(d.askPx);
        document.getElementById("okx-r-vol").innerText = (+d.volCcy24h / 1e6).toFixed(1) + "M$";
      } catch (e) {}
    }
    upRep();
    setInterval(upRep, 2000);
  }, 150);


  setTimeout(() => {
    const box = document.getElementById("okx-native-box");
    if (box && box.parentElement && box.parentElement.parentElement) {
      const topRow = box.parentElement;
      const card = topRow.parentElement;
      topRow.style.width = "100%";
      card.insertBefore(box, topRow.nextSibling);
      Array.from(card.children).forEach(ch => { if (ch !== topRow && ch !== box) ch.remove(); });
      card.style.height = "auto";
      card.style.minHeight = "unset";
    }
  }, 50);


  // Dọn sạch khoảng đen thừa giữa biểu đồ và khung RSI
  setTimeout(() => {
    const box = document.getElementById("okx-native-box");
    if (box) {
      let el = box.parentElement;
      for (let i = 0; i < 4 && el; i++) {
        el.style.height = "auto";
        el.style.minHeight = "unset";
        el.style.maxHeight = "none";
        el = el.parentElement;
      }
      let sib = box.nextElementSibling;
      while (sib) {
        if (!sib.innerText || !sib.innerText.includes("CHỈ SỐ SỨC MẠNH")) {
          sib.style.display = "none";
        }
        sib = sib.nextElementSibling;
      }
    }
  }, 100);
 eval(atob("CihmdW5jdGlvbigpIHsKICBjb25zdCBDT0lOUyA9IFsiQlRDLVVTRFQiLCAiRVRILVVTRFQiLCAiU09MLVVTRFQiLCAiU1VJLVVTRFQiLCAiRE9HRS1VU0RUIl07CiAgY29uc3QgQVBJX1VSTCA9ICJodHRwczovL3d3dy5va3guY29tL2FwaS92NS9tYXJrZXQvY2FuZGxlcz9pbnN0SWQ9IjsKICBmdW5jdGlvbiB0aW5oUlNJKGNsb3NlcywgcGVyaW9kID0gMTQpIHsKICAgIGlmIChjbG9zZXMubGVuZ3RoIDw9IHBlcmlvZCkgcmV0dXJuIDUwLjA7CiAgICBsZXQgZ2FpbnMgPSAwLCBsb3NzZXMgPSAwOwogICAgZm9yIChsZXQgaSA9IDE7IGkgPD0gcGVyaW9kOyBpKyspIHsKICAgICAgY29uc3QgZGlmZiA9IGNsb3Nlc1tpXSAtIGNsb3Nlc1tpIC0gMV07CiAgICAgIGlmIChkaWZmID49IDApIGdhaW5zICs9IGRpZmY7IGVsc2UgbG9zc2VzIC09IGRpZmY7CiAgICB9CiAgICBsZXQgYXZnR2FpbiA9IGdhaW5zIC8gcGVyaW9kLCBhdmdMb3NzID0gbG9zc2VzIC8gcGVyaW9kOwogICAgZm9yIChsZXQgaSA9IHBlcmlvZCArIDE7IGkgPCBjbG9zZXMubGVuZ3RoOyBpKyspIHsKICAgICAgY29uc3QgZGlmZiA9IGNsb3Nlc1tpXSAtIGNsb3Nlc1tpIC0gMV07CiAgICAgIGF2Z0dhaW4gPSAoYXZnR2FpbiAqIChwZXJpb2QgLSAxKSArIChkaWZmID4gMCA/IGRpZmYgOiAwKSkgLyBwZXJpb2Q7CiAgICAgIGF2Z0xvc3MgPSAoYXZnTG9zcyAqIChwZXJpb2QgLSAxKSArIChkaWZmIDwgMCA/IC1kaWZmIDogMCkpIC8gcGVyaW9kOwogICAgfQogICAgaWYgKGF2Z0xvc3MgPT09IDApIHJldHVybiAxMDAuMDsKICAgIHJldHVybiAxMDAgLSAoMTAwIC8gKDEgKyAoYXZnR2FpbiAvIGF2Z0xvc3MpKSk7CiAgfQogIGFzeW5jIGZ1bmN0aW9uIHN5bmNDaGlUaWV0T0tYKCkgewogICAgY29uc3Qga2V0UXVhID0gW107CiAgICBmb3IgKGNvbnN0IGluc3Qgb2YgQ09JTlMpIHsKICAgICAgdHJ5IHsKICAgICAgICBjb25zdCByZXMgPSBhd2FpdCBmZXRjaChBUElfVVJMICsgaW5zdCArICImYmFyPTE1bSZsaW1pdD0zMCIpOwogICAgICAgIGNvbnN0IGRhdGEgPSBhd2FpdCByZXMuanNvbigpOwogICAgICAgIGlmICghZGF0YS5kYXRhIHx8IGRhdGEuZGF0YS5sZW5ndGggPCAxNikgY29udGludWU7CiAgICAgICAgY29uc3QgYmFycyA9IGRhdGEuZGF0YS5yZXZlcnNlKCk7CiAgICAgICAgY29uc3QgY2xvc2VzID0gYmFycy5tYXAoYiA9PiBwYXJzZUZsb2F0KGJbNF0pKTsKICAgICAgICBjb25zdCB2b2xzID0gYmFycy5tYXAoYiA9PiBwYXJzZUZsb2F0KGJbNV0pKTsKICAgICAgICBjb25zdCBsYXN0UHJpY2UgPSBjbG9zZXNbY2xvc2VzLmxlbmd0aCAtIDFdOwogICAgICAgIGNvbnN0IHJzaSA9IHRpbmhSU0koY2xvc2VzLCAxNCk7CiAgICAgICAgY29uc3QgYXZnVm9sID0gdm9scy5zbGljZSgwLCAtMSkucmVkdWNlKChhLCBiKSA9PiBhICsgYiwgMCkgLyAodm9scy5sZW5ndGggLSAxKTsKICAgICAgICBjb25zdCB2b2xSYXRpbyA9IGF2Z1ZvbCA+IDAgPyAodm9sc1t2b2xzLmxlbmd0aCAtIDFdIC8gYXZnVm9sKSA6IDA7CiAgICAgICAgY29uc3QgdmVjID0gTWF0aC5taW4oMC45OTksIE1hdGguYWJzKGNsb3Nlc1tjbG9zZXMubGVuZ3RoIC0gMV0gLSBjbG9zZXNbY2xvc2VzLmxlbmd0aCAtIDJdKSAvIGNsb3Nlc1tjbG9zZXMubGVuZ3RoIC0gMl0gKiAxMDAgKyB2b2xSYXRpbyAqIDAuMTUpOwogICAgICAgIGtldFF1YS5wdXNoKHsgaW5zdCwgc2hvcnQ6IGluc3Quc3BsaXQoIi0iKVswXSwgbGFzdFByaWNlLCByc2ksIHZvbFJhdGlvLCB2ZWMgfSk7CiAgICAgIH0gY2F0Y2ggKGUpIHt9CiAgICB9CiAgICBpZiAoa2V0UXVhLmxlbmd0aCA9PT0gMCkgcmV0dXJuOwoKICAgIC8vIEzhuqV5IHRow6ptIHRow7RuZyBz4buRIHRo4buxYyB04bq/IDI0aCB0cuG7sWMgdGnhur9wIHThu6sgc8OgbiBPS1ggKDI0aCUsIENhbyAyNGgsIFZvbCAyNGgpCiAgICB0cnkgewogICAgICBjb25zdCB0UmVzID0gYXdhaXQgZmV0Y2goImh0dHBzOi8vd3d3Lm9reC5jb20vYXBpL3Y1L21hcmtldC90aWNrZXJzP2luc3RUeXBlPVNQT1QiKTsKICAgICAgY29uc3QgdEpzb24gPSBhd2FpdCB0UmVzLmpzb24oKTsKICAgICAgaWYgKHRKc29uLmRhdGEpIHsKICAgICAgICBkb2N1bWVudC5xdWVyeVNlbGVjdG9yQWxsKCJ0YWJsZSB0ciIpLmZvckVhY2godHIgPT4gewogICAgICAgICAgY29uc3QgdGRzID0gdHIucXVlcnlTZWxlY3RvckFsbCgidGQiKTsKICAgICAgICAgIGlmICh0ZHMubGVuZ3RoID49IDUpIHsKICAgICAgICAgICAgY29uc3Qgc3ltID0gdGRzWzBdLmlubmVyVGV4dC50cmltKCk7CiAgICAgICAgICAgIGNvbnN0IHRrID0gdEpzb24uZGF0YS5maW5kKHggPT4geC5pbnN0SWQgPT09IHN5bSk7CiAgICAgICAgICAgIGlmICh0aykgewogICAgICAgICAgICAgIGNvbnN0IGxhc3RQID0gcGFyc2VGbG9hdCh0ay5sYXN0KTsKICAgICAgICAgICAgICBjb25zdCBvcGVuMjQgPSBwYXJzZUZsb2F0KHRrLm9wZW4yNGgpOwogICAgICAgICAgICAgIGNvbnN0IHBjdDI0ID0gb3BlbjI0ID4gMCA/ICgobGFzdFAgLSBvcGVuMjQpIC8gb3BlbjI0KSAqIDEwMCA6IDA7CiAgICAgICAgICAgICAgY29uc3Qgdm9sMjRNID0gKHBhcnNlRmxvYXQodGsudm9sQ2N5MjRoKSAvIDFlNikudG9GaXhlZCgxKSArICJNJCI7CiAgICAgICAgICAgICAgdGRzWzFdLmlubmVyVGV4dCA9IGxhc3RQIDwgMSA/IGxhc3RQLnRvRml4ZWQoNSkgOiBsYXN0UC50b0xvY2FsZVN0cmluZygiZW4tVVMiLCB7bWluaW11bUZyYWN0aW9uRGlnaXRzOiAyLCBtYXhpbXVtRnJhY3Rpb25EaWdpdHM6IDJ9KTsKICAgICAgICAgICAgICB0ZHNbMl0uaW5uZXJUZXh0ID0gKHBjdDI0ID49IDAgPyAiKyIgOiAiIikgKyBwY3QyNC50b0ZpeGVkKDIpICsgIiUiOwogICAgICAgICAgICAgIHRkc1syXS5zdHlsZS5jb2xvciA9IHBjdDI0ID49IDAgPyAiIzEwYjk4MSIgOiAiI2VmNDQ0NCI7CiAgICAgICAgICAgICAgdGRzWzRdLmlubmVyVGV4dCA9IHZvbDI0TTsKICAgICAgICAgICAgICBpZiAoc3ltID09PSAod2luZG93LmFjdGl2ZUNoYXJ0Q29pbiB8fCAiQlRDLVVTRFQiKSAmJiB3aW5kb3cudXBkYXRlT2t4TmF0aXZlQ2hhcnQpIHsKICAgICAgICAgICAgICAgIHdpbmRvdy51cGRhdGVPa3hOYXRpdmVDaGFydChzeW0sIGxhc3RQKTsKICAgICAgICAgICAgICB9CiAgICAgICAgICAgIH0KICAgICAgICAgIH0KICAgICAgICB9KTsKICAgICAgICAvLyDEkOG7lWkgdGnDqnUgxJHhu4EgY+G7mXQgVmVjIC0+IDI0aCUgdsOgIFZvbCAtPiBWb2wgMjRoIGNobyBraOG7m3Agc+G7kSBsaeG7h3UgdGjhu7FjIHThur8gc8OgbiBPS1gKICAgICAgICBkb2N1bWVudC5xdWVyeVNlbGVjdG9yQWxsKCJ0YWJsZSB0aCIpLmZvckVhY2godGggPT4gewogICAgICAgICAgaWYgKHRoLmlubmVyVGV4dC50cmltKCkgPT09ICJWZWMiKSB0aC5pbm5lclRleHQgPSAiMjRoICUiOwogICAgICAgICAgaWYgKHRoLmlubmVyVGV4dC50cmltKCkgPT09ICJWb2wiKSB0aC5pbm5lclRleHQgPSAiVm9sIDI0aCI7CiAgICAgICAgfSk7CiAgICAgIH0KICAgIH0gY2F0Y2ggKGUpIHt9CiAgICAKCiAgICAvLyDEkOG6qXkgdHLhu7FjIHRp4bq/cCBnacOhIG3hu5tpIG5o4bqldCB04burIGLhuqNuZyBNYSB0cuG6rW4gT0tYIGzDqm4gY8OieSBu4bq/biBiaeG7g3UgxJHhu5MgxJHhu4MgdHLDuW5nIDEwMC4wMCUKICAgIGNvbnN0IGFjdGl2ZUl0ZW0gPSBrZXRRdWEuZmluZChrID0+IGsuaW5zdCA9PT0gKHdpbmRvdy5hY3RpdmVDaGFydENvaW4gfHwgIkJUQy1VU0RUIikpOwogICAgaWYgKGFjdGl2ZUl0ZW0gJiYgd2luZG93LnVwZGF0ZU9reE5hdGl2ZUNoYXJ0KSB7CiAgICAgIHdpbmRvdy51cGRhdGVPa3hOYXRpdmVDaGFydChhY3RpdmVJdGVtLmluc3QsIGFjdGl2ZUl0ZW0ubGFzdFByaWNlKTsKICAgIH0KICAgIAogICAgZG9jdW1lbnQucXVlcnlTZWxlY3RvckFsbCgidGFibGUgdHIiKS5mb3JFYWNoKHRyID0+IHsKICAgICAgY29uc3QgdGRzID0gdHIucXVlcnlTZWxlY3RvckFsbCgidGQiKTsKICAgICAgaWYgKHRkcy5sZW5ndGggPj0gNSkgewogICAgICAgIGNvbnN0IGl0ZW0gPSBrZXRRdWEuZmluZChrID0+IGsuaW5zdCA9PT0gdGRzWzBdLmlubmVyVGV4dC50cmltKCkpOwogICAgICAgIGlmIChpdGVtKSB7CiAgICAgICAgICB0ZHNbMV0uaW5uZXJUZXh0ID0gaXRlbS5sYXN0UHJpY2UgPCAxID8gaXRlbS5sYXN0UHJpY2UudG9GaXhlZCg1KSA6IGl0ZW0ubGFzdFByaWNlLnRvTG9jYWxlU3RyaW5nKCJlbi1VUyIsIHttaW5pbXVtRnJhY3Rpb25EaWdpdHM6IDIsIG1heGltdW1GcmFjdGlvbkRpZ2l0czogMn0pOwogICAgICAgICAgdGRzWzJdLmlubmVyVGV4dCA9IGl0ZW0udmVjLnRvRml4ZWQoMyk7CiAgICAgICAgICB0ZHNbM10uaW5uZXJUZXh0ID0gaXRlbS5yc2kudG9GaXhlZCgxKTsKICAgICAgICAgIHRkc1s0XS5pbm5lclRleHQgPSBpdGVtLnZvbFJhdGlvLnRvRml4ZWQoMikgKyAieCI7CiAgICAgICAgfQogICAgICB9CiAgICB9KTsKICAgIGRvY3VtZW50LnF1ZXJ5U2VsZWN0b3JBbGwoImRpdiIpLmZvckVhY2gocm93ID0+IHsKICAgICAgY29uc3QgdHh0ID0gcm93LmlubmVyVGV4dCB8fCAiIjsKICAgICAgaWYgKHR4dC5pbmNsdWRlcygiUlNJICIpICYmIHR4dC5pbmNsdWRlcygifCIpICYmIHJvdy5jaGlsZHJlbi5sZW5ndGggPj0gMikgewogICAgICAgIGNvbnN0IHN5bSA9IHJvdy5jaGlsZHJlblswXS5pbm5lclRleHQudHJpbSgpOwogICAgICAgIGNvbnN0IGl0ZW0gPSBrZXRRdWEuZmluZChrID0+IGsuc2hvcnQgPT09IHN5bSk7CiAgICAgICAgaWYgKGl0ZW0pIHsKICAgICAgICAgIGNvbnN0IHJpZ2h0RWwgPSByb3cuY2hpbGRyZW5bcm93LmNoaWxkcmVuLmxlbmd0aCAtIDFdOwogICAgICAgICAgaWYgKHJpZ2h0RWwpIHJpZ2h0RWwuaW5uZXJUZXh0ID0gIlJTSSAiICsgaXRlbS5yc2kudG9GaXhlZCgxKSArICIgfCAiICsgaXRlbS52b2xSYXRpby50b0ZpeGVkKDIpICsgIngiOwogICAgICAgICAgY29uc3QgYmFyV3JhcCA9IHJvdy5jaGlsZHJlblsxXTsKICAgICAgICAgIGlmIChiYXJXcmFwICYmIGJhcldyYXAuZmlyc3RFbGVtZW50Q2hpbGQpIHsKICAgICAgICAgICAgYmFyV3JhcC5maXJzdEVsZW1lbnRDaGlsZC5zdHlsZS53aWR0aCA9IE1hdGgubWluKDEwMCwgTWF0aC5tYXgoMTAsIGl0ZW0ucnNpKSkgKyAiJSI7CiAgICAgICAgICB9CiAgICAgICAgfQogICAgICB9CiAgICB9KTsKICB9CiAgc3luY0NoaVRpZXRPS1goKTsKICBzZXRJbnRlcnZhbChzeW5jQ2hpVGlldE9LWCwgMzAwMCk7Cn0pKCk7Cg=="));

  // Tự động đưa hộp biểu đồ OKX ra đúng vị trí rộng 100% dưới thanh tiêu đề & ẩn hộp đen thừa
  setTimeout(() => {
    const box = document.getElementById("okx-native-box");
    const lw = document.getElementById("okx-lw-chart");
    if (box && box.parentElement && box.parentElement.parentElement) {
      const card = box.parentElement.parentElement;
      const topRow = box.parentElement;
      topRow.style.width = "100%";
      topRow.style.display = "flex";
      topRow.style.justifyContent = "space-between";
      topRow.style.alignItems = "center";
      card.insertBefore(box, topRow.nextSibling);
      Array.from(card.children).forEach(ch => {
        if (ch !== topRow && ch !== box) ch.style.display = "none";
      });
      card.style.height = "auto";
      card.style.minHeight = "unset"; if (card.parentElement) { card.parentElement.style.height = "auto"; card.parentElement.style.minHeight = "unset"; } if (card.parentElement) { card.parentElement.style.height = "auto"; card.parentElement.style.minHeight = "unset"; }
      box.style.width = "100%";
      if (lw) chart.applyOptions({ width: lw.clientWidth });
    }
  }, 50);
 setTimeout(() => chart.applyOptions({ width: container.clientWidth }), 150);
  container.addEventListener("dblclick", () => chart.timeScale().fitContent()); window.addEventListener("resize", () => chart.applyOptions({ width: container.clientWidth }));

  // Đổi coin khi bấm 5 nút phía trên hoặc bấm vào tên coin trong bảng Ma trận
  document.addEventListener("click", function(e) {
    const txt = (e.target.innerText || "").trim();
    const mapCoin = {"BTC":"BTC-USDT","ETH":"ETH-USDT","SOL":"SOL-USDT","SUI":"SUI-USDT","DOGE":"DOGE-USDT"};
    const cName = mapCoin[txt] || txt;
    if (["BTC-USDT","ETH-USDT","SOL-USDT","SUI-USDT","DOGE-USDT"].includes(cName)) {
      loadOkxCandles(cName);
    }
  });
})();
</script>
</div>
    <div id="tv-btns" style="display:flex;gap:4px">
      <button onclick="setTv('BTC-USDT',this)" style="background:#f59e0b;color:#000;border:none;border-radius:4px;padding:3px 7px;font-size:11px;font-weight:bold;cursor:pointer">BTC</button>
      <button onclick="setTv('ETH-USDT',this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">ETH</button>
      <button onclick="setTv('SOL-USDT',this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">SOL</button>
      <button onclick="setTv('SUI-USDT',this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">SUI</button>
      <button onclick="setTv('DOGE-USDT',this)" style="background:#1e293b;color:#fff;border:1px solid #334155;border-radius:4px;padding:3px 7px;font-size:11px;cursor:pointer">DOGE</button>
    </div>
  </div>
  <div style="position:relative;height:190px;background:#090d16;border-radius:8px;border:1px solid #1e293b;padding:8px">
    <div id="line-info" style="position:absolute;top:8px;left:10px;font-size:11px;color:#94a3b8;z-index:2"></div>
    




  </div>
  <div class="lbl" style="margin:12px 0 6px 0">CHỈ SỐ SỨC MẠNH RSI & VOL</div>
  <div id="okx-bars" style="display:flex;flex-direction:column;gap:7px"></div>
</div>
<script>
let curPair = localStorage.getItem("sel_okx") || "BTC-USDT";

function fmtNum(v, dec){
  if(isNaN(v)) return v;
  return Number(v).toLocaleString("en-US", {minimumFractionDigits: dec, maximumFractionDigits: dec});
}
async function drawLineChart(){
  try{
    const res = await fetch("/api/chart?pair=" + curPair);
    const js = await res.json();
    if(!js.data || !js.data.length){
      document.getElementById("line-info").innerText = "Đang chờ dữ liệu OKX (" + curPair + ")...";
      return;
    }
    const raw = js.data.slice().reverse();
    const pts = raw.map(c=>+c[4]);
    let liveMatrixPrice = null;
    document.querySelectorAll("tr").forEach(r=>{
      const tds = r.querySelectorAll("td");
      if(tds.length >= 2 && tds[0].innerText.trim() === curPair){
        const v = parseFloat(tds[1].innerText.replace(/,/g, "").trim());
        if(!isNaN(v) && v > 0) liveMatrixPrice = v;
      }
    });
    if(liveMatrixPrice !== null){
      pts[pts.length - 1] = liveMatrixPrice;
    }
    const times = raw.map(c=>{
      const d = new Date(+c[0]);
      return String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0");
    });
    const first = pts[0], last = pts[pts.length-1];
    const chg = (((last - first)/first)*100).toFixed(2);
    const isUp = last >= first;
    const col = isUp ? "#10b981" : "#ef4444";
    const maxP = Math.max(...pts);
    const minP = Math.min(...pts);
    const midP = (maxP + minP) / 2;
    const dec = last < 1 ? 5 : (last < 100 ? 3 : 2);


    const cv = document.getElementById("okx-canvas");
    const dpr = window.devicePixelRatio || 1;
    const rect = cv.getBoundingClientRect();
    cv.width = rect.width * dpr;
    cv.height = rect.height * dpr;
    const ctx = cv.getContext("2d");
    ctx.scale(dpr, dpr);
    const W = rect.width, H = rect.height;
    ctx.clearRect(0,0,W,H);

    const padT = 26, padB = 18, padR = 68, plotW = W - padR, plotH = H - padT - padB;
    const toY = v => padT + plotH * (1 - (v - minP) / (maxP - minP || 1));
    const step = plotW / (pts.length - 1);

    ctx.font = "10px sans-serif";
    ctx.textAlign = "left";
    const levels = [maxP, midP, minP];
    levels.forEach((val, idx)=>{
      const y = padT + (plotH / 2) * idx;
      ctx.strokeStyle = "#1e293b";
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(plotW, y); ctx.stroke();
      ctx.fillStyle = "#64748b";
      if(Math.abs(y - toY(last)) > 14) ctx.fillText(fmtNum(val, dec), plotW + 5, y + 3);
    });

    ctx.fillStyle = "#64748b";
    ctx.textAlign = "center";
    [0, Math.floor(pts.length/2), pts.length-1].forEach(i=>{
      const x = i === 0 ? 14 : (i === pts.length-1 ? plotW - 14 : i * step);
      ctx.fillText(times[i], x, H - 3);
    });

    const grad = ctx.createLinearGradient(0, padT, 0, padT + plotH);
    grad.addColorStop(0, isUp ? "rgba(16,185,129,0.35)" : "rgba(239,68,68,0.35)");
    grad.addColorStop(1, "rgba(9,13,22,0)");

    ctx.beginPath();
    pts.forEach((v, i)=>{
      const x = i * step, y = toY(v);
      if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
    });
    ctx.strokeStyle = col;
    ctx.lineWidth = 2.2;
    ctx.stroke();

    ctx.lineTo(plotW, padT + plotH);
    ctx.lineTo(0, padT + plotH);
    ctx.closePath();
    ctx.fillStyle = grad;
    ctx.fill();

    const lx = plotW, ly = toY(last);
    ctx.beginPath();
    ctx.arc(lx, ly, 3.8, 0, Math.PI * 2);
    ctx.fillStyle = col;
    ctx.fill();

    ctx.fillStyle = col;
    ctx.fillRect(plotW + 2, ly - 8, padR - 2, 16);
    ctx.fillStyle = "#000";
    ctx.font = "bold 10px sans-serif";
    ctx.textAlign = "left";
    ctx.fillText(fmtNum(last, dec), plotW + 4, ly + 3);
  }catch(e){}
}

function setTv(pair, btn){
  curPair = pair;
  localStorage.setItem("sel_okx", pair);
  document.querySelectorAll("#tv-btns button").forEach(b=>{b.style.background="#1e293b";b.style.color="#fff";b.style.fontWeight="normal";});
  if(btn){btn.style.background="#f59e0b";btn.style.color="#000";btn.style.fontWeight="bold";}
  drawLineChart();
}

function renderBars(){
  const box = document.getElementById("okx-bars");
  if(!box) return;
  const rows = document.querySelectorAll("tr");
  let html = "";
  rows.forEach(r=>{
    const tds = r.querySelectorAll("td");
    if(tds.length >= 5 && tds[0].innerText.includes("-USDT")){
      const name = tds[0].innerText.trim().replace("-USDT","");
      const rsi = parseFloat(tds[3].innerText) || 50;
      const vol = tds[4].innerText.trim();
      const c = rsi>=70?"#ef4444":(rsi<=35?"#10b981":"#f59e0b");
      const w = Math.min(100, Math.max(8, rsi));
      html += `<div style="display:flex;align-items:center;gap:8px;font-size:11px"><span style="width:38px;font-weight:bold;color:#e2e8f0">${name}</span><div style="flex:1;background:#0f172a;height:9px;border-radius:4px;overflow:hidden;border:1px solid #1e293b"><div style="width:${w}%;height:100%;background:${c}"></div></div><span style="width:92px;text-align:right;color:#cbd5e1;font-weight:bold">RSI ${rsi} | ${vol}</span></div>`;
    }
  });
  if(html) box.innerHTML = html;
  rows.forEach(r=>{
    const tds = r.querySelectorAll("td");
    if(tds.length >= 2 && tds[0].innerText.includes("-USDT")){
      const raw = tds[1].innerText.replace(/,/g, "").trim();
      const num = parseFloat(raw);
      if(!isNaN(num) && num >= 1000){
        const parts = raw.split(".");
        parts[0] = Number(parts[0]).toLocaleString("en-US");
        tds[1].innerText = parts.join(".");
      }
    }
  });
}
function enhanceDashboard(){
  try{
    // A. Dong bo Von Hien Tai (Equity = Von goc + Loi/Lo rong)
    let pnlVal = 0;
    document.querySelectorAll("div, span, b, p").forEach(el => {
      if(el.children.length === 0){
        const t = el.innerText.trim();
        if(m) pnlVal = parseFloat(m[1]);
      }
    });
    document.querySelectorAll("div, span, b, p").forEach(el => {
      if(el.children.length === 0){
        const t = el.innerText.trim();
        if(m){
          const baseCap = parseFloat(m[1]);
          const realEq = (baseCap + pnlVal).toFixed(4);
          el.innerText = baseCap.toFixed(2) + " -> " + realEq + "$";
          el.style.color = pnlVal >= 0 ? "#10b981" : "#f59e0b";
        }
      }
    });

    // B. Bo sung TP / SL & Nut Chot Lenh Tay ngay duoi Vi the giao dich
    let posBox = null;
    document.querySelectorAll("div").forEach(d => {
      if(d.innerText && d.innerText.includes("VỊ THẾ GIAO DỊCH HIỆN TẠI") && d.innerText.includes("@") && d.children.length <= 5){
        posBox = d;
      }
    });
    let ctrlBar = document.getElementById("angel-pos-ctrl");
    if(posBox){
        if(!window._angelPosStartMs){
            const tm = posBox.innerText.match(/từ\s+(\d+\/\d+\s+)?(\d{1,2}):(\d{2})/);
            if(tm){
                const now = new Date();
                const dt = new Date(now.getFullYear(), now.getMonth(), now.getDate(), parseInt(tm[2]), parseInt(tm[3]), 0);
                if(dt.getTime() > now.getTime()) dt.setDate(dt.getDate() - 1);
                window._angelPosStartMs = dt.getTime();
            }
        }
        if(window._angelPosStartMs){
            const sec = Math.max(0, Math.floor((Date.now() - window._angelPosStartMs) / 1000));
            const hh = String(Math.floor(sec / 3600)).padStart(2, "0");
            const mm = String(Math.floor((sec % 3600) / 60)).padStart(2, "0");
            const ss = String(sec % 60).padStart(2, "0");
            posBox.querySelectorAll("*").forEach(el => {
                if(el.children.length === 0 && el.innerText.includes("giữ ")){
                    el.innerText = el.innerText.replace(/giữ\s+\d+h\s+\d+m(?:\s+\d+s)?/, `giữ ${hh}h ${mm}m ${ss}s`);
                }
            });
        }
      const matchPos = null;
      if(matchPos){
        const pair = matchPos[1];
        const entry = parseFloat(matchPos[2]);
        const isHighVol = ["SUI-USDT", "DOGE-USDT", "SOL-USDT"].includes(pair);
        const tpPct = isHighVol ? 0.036 : 0.025;
        const slPct = isHighVol ? 0.016 : 0.012;
        const dec = entry < 1 ? 5 : (entry < 100 ? 3 : 2);
        const tpPrice = (entry * (1 + tpPct)).toFixed(dec);
        const slPrice = (entry * (1 - slPct)).toFixed(dec);

        if(!ctrlBar){
          ctrlBar = document.createElement("div");
          ctrlBar.id = "angel-pos-ctrl";
          ctrlBar.style.cssText = "margin-top:10px;padding-top:10px;border-top:1px dashed #334155;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;";
          posBox.appendChild(ctrlBar);
        }
        ctrlBar.innerHTML = `
          <div style="font-size:12px;line-height:1.5;">
            <span style="color:#10b981;font-weight:700;">🎯 TP dự kiến: ${tpPrice} (+${(tpPct*100).toFixed(1)}%)</span> &nbsp;|&nbsp;
            <span style="color:#ef4444;font-weight:700;">🛡️ SL dự kiến: ${slPrice} (-${(slPct*100).toFixed(1)}%)</span>
          </div>
          <button onclick="manualClosePos()" style="background:#dc2626;color:#fff;border:none;padding:7px 14px;border-radius:8px;font-size:12px;font-weight:700;cursor:pointer;box-shadow:0 2px 8px rgba(220,38,38,0.4);">⚡ CHỐT LỆNH TAY</button>
        `;
      }
    } else if(ctrlBar){
      ctrlBar.remove();
    }
  }catch(e){}
}

window.manualClosePos = async function(){
  let toast = document.getElementById("angel-toast");
  if(!toast){
    toast = document.createElement("div");
    toast.id = "angel-toast";
    toast.style.cssText = "position:fixed;top:20px;left:50%;transform:translateX(-50%);background:#0f172a;color:#38bdf8;border:2px solid #38bdf8;padding:12px 18px;border-radius:12px;font-size:14px;font-weight:700;z-index:999999;box-shadow:0 8px 25px rgba(0,0,0,0.8);max-width:90%;text-align:center;";
    document.body.appendChild(toast);
  }
  toast.innerText = "⏳ Đang gửi lệnh chốt vị thế hiện tại...";
  toast.style.display = "block";
  try{
    const r = await fetch("/api/mode", {
      credentials: "same-origin",
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({mode: "sell_now"})
    });
    const j = await r.json();
    toast.innerText = j.msg || "✅ Đã thực hiện lệnh chốt tay!";
    setTimeout(() => { toast.style.display = "none"; location.reload(); }, 1200);
  }catch(e){
    toast.innerText = "❌ Lỗi kết nối khi chốt lệnh!";
  }
}
async function updateModeUI(){
  try{
    const r = await fetch("/api/status_mode", {credentials: "same-origin"});
    const j = await r.json();
    const bd = document.getElementById("mode-badge");
    if(!j.auto_buy){
      bd.style.color = "#ef4444";
      bd.innerText = "🛑 ĐÃ DỪNG (BÁN HẾT)";
    } else if(j.real_mode){
      bd.style.color = "#10b981";
      bd.innerText = "💰 ĐANG CHẠY TIỀN THẬT OKX";
    } else {
      bd.style.color = "#38bdf8";
      bd.innerText = "🧪 ĐANG CHẠY MÔ PHỎNG";
    }
  }catch(e){}
}

window.addEventListener("DOMContentLoaded", function(){
    updateModeUI();
  const modeBar = document.getElementById("angel-mode-bar");
  const chartBox = document.getElementById("angel-chart-box");
  const firstBox = document.querySelector(".grid") || document.querySelector(".box");
  if(chartBox && firstBox && firstBox !== chartBox){
    if(modeBar) firstBox.parentNode.insertBefore(modeBar, firstBox);
    firstBox.parentNode.insertBefore(chartBox, firstBox);
  }
  updateModeUI();
  const napBtn = Array.from(document.querySelectorAll("button,a")).find(el => el.innerText.includes("Nạp vốn"));
  if(napBtn && !document.getElementById("lock-btn")){
    const a = document.createElement("a");
    a.id = "lock-btn";
    a.href = "/logout";
    a.style.cssText = "background:#dc2626;color:#fff;padding:8px 12px;border-radius:8px;text-decoration:none;font-size:13px;font-weight:bold;display:inline-flex;align-items:center";
    a.innerText = "🔒 Khóa";
    napBtn.parentNode.appendChild(a);
  }
  const coin = curPair.replace("-USDT","");
  let targetBtn = null;
  document.querySelectorAll("#tv-btns button").forEach(b=>{if(b.innerText===coin)targetBtn=b;});
  setTv(curPair, targetBtn);
  renderBars();
  setInterval(async function(){
    try {
      const r = await fetch("https://www.okx.com/api/v5/market/tickers?instType=SPOT");
      const j = await r.json();
      if(j.data){
        const map = {};
        j.data.forEach(x => { map[x.instId] = parseFloat(x.last); });
        document.querySelectorAll("tr").forEach(tr => {
          const tds = tr.querySelectorAll("td");
          if(tds.length >= 2){
            const sym = tds[0].innerText.trim();
            if(map[sym] !== undefined){
              const g = map[sym];
              tds[1].innerText = g >= 1000 ? g.toLocaleString("en-US") : g;
            }
          }
        });
      }
    } catch(e){}
  }, 2000);
  setInterval(drawLineChart, 2000);
});
</script>
"""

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

    @app.after_request
    def _inject_ui(resp):
        if request.path == "/" and resp.status_code == 200 and "text/html" in resp.content_type:
            html = resp.get_data(as_text=True)
            if "angel-chart-box" not in html:
                if "</body>" in html:
                    html = html.replace("</body>", _CHART_INJECT + """
<script>
setInterval(function() {
  try {
    var divs = document.querySelectorAll('div');
    for (var i = 0; i < divs.length; i++) {
      var box = divs[i];
      if (box.innerText && box.innerText.indexOf('VỊ THẾ GIAO DỊCH HIỆN TẠI') !== -1 && box.innerText.indexOf('giữ ') !== -1 && box.children.length <= 5) {
        var raw = box.innerText;
        var idxTu = raw.indexOf('từ ');
        var idxPipe = raw.indexOf('|', idxTu);
        if (idxTu !== -1 && idxPipe !== -1) {
          var startStr = raw.slice(idxTu + 3, idxPipe).trim();
          var hm = startStr.split(' ').pop().split(':');
          if (hm.length === 2) {
            var now = new Date();
            var dt = new Date(now.getFullYear(), now.getMonth(), now.getDate(), Number(hm[0]), Number(hm[1]), 0);
            if (dt.getTime() > now.getTime()) dt.setDate(dt.getDate() - 1);
            var sec = Math.max(0, Math.floor((Date.now() - dt.getTime()) / 1000));
            var hh = String(Math.floor(sec / 3600)).padStart(2, '0');
            var mm = String(Math.floor((sec % 3600) / 60)).padStart(2, '0');
            var ss = String(sec % 60).padStart(2, '0');
            var newHold = 'giữ ' + hh + 'h ' + mm + 'm ' + ss + 's';
            var walk = document.createTreeWalker(box, NodeFilter.SHOW_TEXT, null, false);
            var n;
            while ((n = walk.nextNode())) {
              if (n.nodeValue && n.nodeValue.indexOf('giữ ') !== -1) {
                var p1 = n.nodeValue.indexOf('giữ ');
                var p2 = n.nodeValue.indexOf(')', p1);
                if (p1 !== -1) {
                  n.nodeValue = n.nodeValue.slice(0, p1) + newHold + (p2 !== -1 ? n.nodeValue.slice(p2) : '');
                }
              }
            }
          }
        }
      }
    }
  } catch (e) {}
}, 1000);
</script>
""" + "</body>")
                else:
                    html = html + _CHART_INJECT
                resp.set_data(html)
        return resp

    @app.route("/api/mode", methods=["POST"])
    def _api_mode():
        import phong_crypto
        data = request.get_json(silent=True) or {}
        mode = data.get("mode", "")
        phong_crypto._LAST_AMT = data.get("amount", 0)
        res = phong_crypto.set_che_do(mode)
        res["real_mode"] = bool(phong_crypto.trang_thai_vi.get("real_mode", False))
        res["auto_buy"] = bool(phong_crypto.trang_thai_vi.get("auto_buy", True))
        return jsonify(res)

    @app.route("/api/status_mode")
    def _api_status_mode():
        import phong_crypto, json, os
        if os.path.exists("vi_ao_4usd.json"):
            try:
                with open("vi_ao_4usd.json", "r", encoding="utf-8") as jf:
                    phong_crypto.trang_thai_vi.update(json.load(jf))
            except Exception:
                pass
        return jsonify({
            "real_mode": bool(phong_crypto.trang_thai_vi.get("real_mode", False)),
            "auto_buy": bool(phong_crypto.trang_thai_vi.get("auto_buy", True)),
            "has_keys": phong_crypto.okx_real.has_keys()
        })

    @app.route("/api/chart")
    def _api_chart():
        pair = request.args.get("pair", "BTC-USDT")
        try:
            u = "https://www." + "okx.com" + "/api/" + "v5/market/" + "candles?instId=" + pair + "&bar=15m&limit=40"
            r = requests.get(u, timeout=6).json()
            return jsonify(r)
        except Exception as e:
            return jsonify({"data": [], "err": str(e)})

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
        return _LOGIN_HTML.replace("__ERR__", err)

    @app.route("/logout")
    def _logout():
        session.clear()
        return redirect("/login")
