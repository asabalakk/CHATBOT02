import py_compile

with open("phong_crypto.py", "r", encoding="utf-8") as f:
    txt = f.read()

# Tu dong nap tong_thang va tong_thua tu BO_NHO_HOC Telegram vao trang_thai_vi khi khoi dong
sync_code = '''
tai_bo_nho_tg()
if BO_NHO_HOC.get("tong_thang", 0) > 0 or BO_NHO_HOC.get("tong_thua", 0) > 0:
    trang_thai_vi["thang"] = max(trang_thai_vi.get("thang", 0), BO_NHO_HOC.get("tong_thang", 0))
    trang_thai_vi["tong_lenh"] = max(trang_thai_vi.get("tong_lenh", 0), BO_NHO_HOC.get("tong_thang", 0) + BO_NHO_HOC.get("tong_thua", 0))
'''

if "tai_bo_nho_tg()" in txt and "trang_thai_vi[\"thang\"] = max" not in txt:
    txt = txt.replace("tai_bo_nho_tg()", sync_code.strip(), 1)

with open("phong_crypto.py", "w", encoding="utf-8") as f:
    f.write(txt)

py_compile.compile("phong_crypto.py", doraise=True)
print("DA DONG BO TY LE THANG TU BO NHO TELEGRAM THANH CONG!")
