import py_compile

with open("auth_lock.py", "r", encoding="utf-8") as f:
    txt = f.read()

old_block = """    @app.route("/api/mode", methods=["POST"])
    def _api_mode():
        import phong_crypto
        d = request.get_json(silent=True) or {}
        res = phong_crypto.set_che_do(d.get("mode", "sim"))
        return jsonify(res)"""

new_block = """    @app.route("/api/mode", methods=["POST"])
    def _api_mode():
        import phong_crypto
        d = request.get_json(silent=True) or {}
        res = phong_crypto.set_che_do(d.get("mode", "sim"))
        res["real_mode"] = bool(phong_crypto.trang_thai_vi.get("real_mode", False))
        res["auto_buy"] = bool(phong_crypto.trang_thai_vi.get("auto_buy", True))
        return jsonify(res)"""

assert old_block in txt, "Khong tim thay _api_mode"
txt = txt.replace(old_block, new_block, 1)

with open("auth_lock.py", "w", encoding="utf-8") as f:
    f.write(txt)

py_compile.compile("auth_lock.py", doraise=True)
print("DA DONG BO NUT BAN & DUNG THANH CONG 100%!")
