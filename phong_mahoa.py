import base64
import json
import os

FILE_KEY = "matkhau_matran.json"
DEFAULT_KEY = {"m2": [[3, 5], [1, 2]], "xor": 173}

def lay_key():
    if os.path.exists(FILE_KEY):
        with open(FILE_KEY, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_KEY

def doi_key(a, b, c):
    m = [[1, a], [b, a * b + 1]]
    data = {"m2": m, "xor": (a + b + c) % 250 + 1}
    with open(FILE_KEY, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return m

def ma_hoa_4_tang(text):
    key = lay_key()
    m = key["m2"]
    xor_k = key["xor"]
    raw = text.encode("utf-8")[::-1]
    xored = bytes([b ^ xor_k for b in raw])
    pad = len(xored) % 2
    if pad:
        xored += b"\x00"
    res = bytearray([pad])
    for i in range(0, len(xored), 2):
        v1, v2 = xored[i], xored[i+1]
        c1 = (m[0][0] * v1 + m[0][1] * v2) % 256
        c2 = (m[1][0] * v1 + m[1][1] * v2) % 256
        res.extend([c1, c2])
    return base64.b64encode(bytes(res)).decode("utf-8")

def giai_ma_4_tang(cipher_text):
    try:
        key = lay_key()
        m = key["m2"]
        xor_k = key["xor"]
        inv = [
            [m[1][1] % 256, (-m[0][1]) % 256],
            [(-m[1][0]) % 256, m[0][0] % 256]
        ]
        decoded = base64.b64decode(cipher_text.strip().encode("utf-8"))
        pad = decoded[0]
        data = decoded[1:]
        unmatrix = bytearray()
        for i in range(0, len(data), 2):
            c1, c2 = data[i], data[i+1]
            v1 = (inv[0][0] * c1 + inv[0][1] * c2) % 256
            v2 = (inv[1][0] * c1 + inv[1][1] * c2) % 256
            unmatrix.extend([v1, v2])
        if pad == 1:
            unmatrix = unmatrix[:-1]
        unxored = bytes([b ^ xor_k for b in unmatrix])
        return unxored[::-1].decode("utf-8")
    except Exception:
        return "❌ Sai mật mã hoặc sai khóa ma trận!"
