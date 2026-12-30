import os, time, json, hmac, base64, hashlib, requests
from datetime import datetime, timezone

def has_keys():
    return all(os.environ.get(k, "").strip() for k in ("OKX_API_KEY", "OKX_SECRET_KEY", "OKX_PASSPHRASE"))

def _sign(ts, method, path, body=""):
    sec = os.environ.get("OKX_SECRET_KEY", "").strip().encode("utf-8")
    msg = f"{ts}{method}{path}{body}".encode("utf-8")
    return base64.b64encode(hmac.new(sec, msg, hashlib.sha256).digest()).decode("utf-8")

def _headers(method, path, body=""):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    return {
        "OK-ACCESS-KEY": os.environ.get("OKX_API_KEY", "").strip(),
        "OK-ACCESS-SIGN": _sign(ts, method, path, body),
        "OK-ACCESS-TIMESTAMP": ts,
        "OK-ACCESS-PASSPHRASE": os.environ.get("OKX_PASSPHRASE", "").strip(),
        "Content-Type": "application/json"
    }

def get_usdt_balance():
    if not has_keys():
        return None
    try:
        path = "/api/v5/account/balance?ccy=USDT"
        u = "https://www." + "okx.com" + path
        r = requests.get(u, headers=_headers("GET", path), timeout=6).json()
        if r.get("code") == "0" and r.get("data"):
            details = r["data"][0].get("details", [])
            for d in details:
                if d.get("ccy") == "USDT":
                    return float(d.get("availBal", 0))
    except Exception:
        pass
    return None

def place_market_order(inst_id, side, sz):
    if not has_keys():
        return {"ok": False, "msg": "Chưa cấu hình API Key OKX"}
    try:
        path = "/api/v5/trade/order"
        u = "https://www." + "okx.com" + path
        payload = {"instId": inst_id, "tdMode": "cash", "side": side, "ordType": "market", "sz": str(sz)}
        if side == "buy":
            payload["tgtCcy"] = "quote_ccy"
        body = json.dumps(payload)
        r = requests.post(u, headers=_headers("POST", path, body), data=body, timeout=8).json()
        if r.get("code") == "0":
            return {"ok": True, "data": r.get("data")}
        return {"ok": False, "msg": r.get("msg", "Lỗi OKX")}
    except Exception as e:
        return {"ok": False, "msg": str(e)}

def place_algo_tp_sl(inst_id, sz, tp_px, sl_px):
    if not has_keys():
        return {"ok": False, "msg": "Chưa có API Key"}
    try:
        path = "/api/v5/trade/order-algo"
        u = "https://www." + "okx.com" + path
        payload = {
            "instId": inst_id,
            "tdMode": "cash",
            "side": "sell",
            "ordType": "oco",
            "sz": str(sz),
            "tpTriggerPx": str(round(tp_px, 6)),
            "tpOrdPx": "-1",
            "slTriggerPx": str(round(sl_px, 6)),
            "slOrdPx": "-1"
        }
        body = json.dumps(payload)
        r = requests.post(u, headers=_headers("POST", path, body), data=body, timeout=8).json()
        if r.get("code") == "0":
            return {"ok": True, "data": r.get("data")}
        return {"ok": False, "msg": r.get("msg", "Lỗi đặt TP/SL sàn")}
    except Exception as e:
        return {"ok": False, "msg": str(e)}
