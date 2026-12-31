import py_compile

with open("auth_lock.py", "r", encoding="utf-8") as f:
    txt = f.read()

bad_block = '''
@app.route("/api/sim_wallet", methods=["POST"])
def _api_sim_wallet():
    import phong_crypto
    data = request.get_json(silent=True) or {}
    act = data.get("action", "")
    amt = data.get("amount", 0)
    return jsonify(phong_crypto.dieu_chinh_von_ao(act, amt))
'''

good_block = '''
    @app.route("/api/sim_wallet", methods=["POST"])
    def _api_sim_wallet():
        import phong_crypto
        data = request.get_json(silent=True) or {}
        act = data.get("action", "")
        amt = data.get("amount", 0)
        return jsonify(phong_crypto.dieu_chinh_von_ao(act, amt))
'''

assert bad_block in txt, "Khong tim thay doan can sua thut le"
txt = txt.replace(bad_block, good_block, 1)

with open("auth_lock.py", "w", encoding="utf-8") as f:
    f.write(txt)

py_compile.compile("auth_lock.py", doraise=True)
print("SUA THUT LE & DAY CODE NAP/RUT VON AO THANH CONG!")
