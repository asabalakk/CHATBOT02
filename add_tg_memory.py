import py_compile

with open("phong_crypto.py", "r", encoding="utf-8") as f:
    txt = f.read()

# 1. Them ham doc/ghi bo nho qua Tin nhan ghim Telegram (-5575914272)
mem_engine = '''
TG_MEM_CHAT_ID = "-5575914272"
BO_NHO_HOC = {"chuoi_thua": 0, "tong_thang": 0, "tong_thua": 0, "nguong_vec": 0.80, "msg_id": None}

def tai_bo_nho_tg():
    tk = os.environ.get("CRYPTO_BOT_TOKEN", "").strip()
    if not tk:
        return
    try:
        r = requests.get(f"https://telegram.org{tk}/getChat", params={"chat_id": TG_MEM_CHAT_ID}, timeout=8).json()
        pin = r.get("result", {}).get("pinned_message", {})
        txt_pin = pin.get("text", "")
        if "#ANGEL_MEM:" in txt_pin:
            raw_json = txt_pin.split("#ANGEL_MEM:", 1)[1].strip()
            data = json.loads(raw_json)
            BO_NHO_HOC.update(data)
            BO_NHO_HOC["msg_id"] = pin.get("message_id")
    except Exception:
        pass

def cap_nhat_bo_nho_tg(la_lenh_thang):
    if la_lenh_thang:
        BO_NHO_HOC["tong_thang"] = BO_NHO_HOC.get("tong_thang", 0) + 1
        BO_NHO_HOC["chuoi_thua"] = 0
        BO_NHO_HOC["nguong_vec"] = 0.80
    else:
        BO_NHO_HOC["tong_thua"] = BO_NHO_HOC.get("tong_thua", 0) + 1
        BO_NHO_HOC["chuoi_thua"] = BO_NHO_HOC.get("chuoi_thua", 0) + 1
        if BO_NHO_HOC["chuoi_thua"] == 1:
            BO_NHO_HOC["nguong_vec"] = 0.83
        else:
            BO_NHO_HOC["nguong_vec"] = 0.87

    tk = os.environ.get("CRYPTO_BOT_TOKEN", "").strip()
    if not tk:
        return
    payload_str = json.dumps({
        "chuoi_thua": BO_NHO_HOC["chuoi_thua"],
        "tong_thang": BO_NHO_HOC["tong_thang"],
        "tong_thua": BO_NHO_HOC["tong_thua"],
        "nguong_vec": BO_NHO_HOC["nguong_vec"]
    })
    noi_dung = f"🧠 BỘ NHỚ TỰ HỌC ANGEL BOT\\n• Thắng/Thua: {BO_NHO_HOC['tong_thang']}W - {BO_NHO_HOC['tong_thua']}L\\n• Chuỗi thua hiện tại: {BO_NHO_HOC['chuoi_thua']}\\n• Ngưỡng Vec thích nghi: {BO_NHO_HOC['nguong_vec']:.2f}\\n#ANGEL_MEM:{payload_str}"
    try:
        mid = BO_NHO_HOC.get("msg_id")
        if mid:
            res = requests.post(f"https://telegram.org{tk}/editMessageText", json={
                "chat_id": TG_MEM_CHAT_ID, "message_id": mid, "text": noi_dung
            }, timeout=8).json()
            if res.get("ok"):
                return
        res = requests.post(f"https://telegram.org{tk}/sendMessage", json={
            "chat_id": TG_MEM_CHAT_ID, "text": noi_dung
        }, timeout=8).json()
        if res.get("ok"):
            new_mid = res["result"]["message_id"]
            BO_NHO_HOC["msg_id"] = new_mid
            requests.post(f"https://telegram.org{tk}/pinChatMessage", json={
                "chat_id": TG_MEM_CHAT_ID, "message_id": new_mid, "disable_notification": True
            }, timeout=8)
    except Exception:
        pass

tai_bo_nho_tg()
'''

assert "def lay_okx(" in txt, "Khong tim thay def lay_okx("
txt = txt.replace("def lay_okx(", mem_engine + "\ndef lay_okx(", 1)

# 2. Thay nguong cung 0.80 bang nguong tu hoc BO_NHO_HOC["nguong_vec"]
txt = txt.replace("tv >= 0.80", 'tv >= BO_NHO_HOC.get("nguong_vec", 0.80)')
txt = txt.replace("chờ Vec >= 0.80", 'chờ Vec >= {BO_NHO_HOC.get("nguong_vec", 0.80):.2f}')

# 3. Tu dong goi cap_nhat_bo_nho_tg khi chot lenh (ca tu dong lan chot tay)
old_close_hook = 'trang_thai_vi.update({"dang_giu": None, "gia_mua": 0.0, "so_luong": 0.0, "ts_vao": 0, "max_tl": 0.0})'
new_close_hook = 'cap_nhat_bo_nho_tg(lr > 0)\n            ' + old_close_hook
assert old_close_hook in txt, "Khong tim thay doan dong lenh"
txt = txt.replace(old_close_hook, new_close_hook)

with open("phong_crypto.py", "w", encoding="utf-8") as f:
    f.write(txt)
py_compile.compile("phong_crypto.py", doraise=True)
print("DA TICH HOP BO NHO TU HOC TREN NHOM TELEGRAM THANH CONG!")
