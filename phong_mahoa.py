import base64
import json
import os

FILE_KEY = "matkhau_matran.json"
DEFAULT_KEY = {
    "m2": [[3, 5], [1, 2]],
    "m3": [[1, 2, 3], [0, 1, 4], [5, 6, 0]],
    "xor": 173
}

def lay_key():
    if os.path.exists(FILE_KEY):
        try:
            with open(FILE_KEY, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "m3" not in data:
                    data["m3"] = DEFAULT_KEY["m3"]
                return data
        except Exception:
            pass
    return DEFAULT_KEY

def doi_key(a, b, c=1):
    # Ma trận 2x2 det = 1
    m2 = [[1, a], [b, a * b + 1]]
    # Ma trận 3x3 Unimodular det = 1 (luôn khả nghịch 100% với mọi số nguyên a, b, c)
    m3 = [
        [1, a, b],
        [0, 1, c],
        [0, 0, 1]
    ]
    data = {"m2": m2, "m3": m3, "xor": (a + b + c) % 250 + 1}
    with open(FILE_KEY, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return m2, m3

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
        return "❌ Sai mật mã hoặc sai khóa ma trận 2x2!"

def ma_hoa_3x3(text):
    key = lay_key()
    m = key["m3"]
    xor_k = (key["xor"] * 3) % 251 + 1
    raw = text.encode("utf-8")[::-1]
    xored = bytes([b ^ xor_k for b in raw])
    pad = (3 - (len(xored) % 3)) % 3
    xored += b"\x00" * pad
    res = bytearray([pad])
    for i in range(0, len(xored), 3):
        v1, v2, v3 = xored[i], xored[i+1], xored[i+2]
        c1 = (m[0][0]*v1 + m[0][1]*v2 + m[0][2]*v3) % 256
        c2 = (m[1][0]*v1 + m[1][1]*v2 + m[1][2]*v3) % 256
        c3 = (m[2][0]*v1 + m[2][1]*v2 + m[2][2]*v3) % 256
        res.extend([c1, c2, c3])
    return base64.b64encode(bytes(res)).decode("utf-8")

def giai_ma_3x3(cipher_text):
    try:
        key = lay_key()
        m = key["m3"]
        xor_k = (key["xor"] * 3) % 251 + 1
        # Tính ma trận nghịch đảo 3x3 (det = 1)
        a, b, c = m[0]
        d, e, f = m[1]
        g, h, i = m[2]
        inv = [
            [(e*i - f*h) % 256, (c*h - b*i) % 256, (b*f - c*e) % 256],
            [(f*g - d*i) % 256, (a*i - c*g) % 256, (c*d - a*f) % 256],
            [(d*h - e*g) % 256, (b*g - a*h) % 256, (a*e - b*d) % 256]
        ]
        decoded = base64.b64decode(cipher_text.strip().encode("utf-8"))
        pad = decoded[0]
        data = decoded[1:]
        unmatrix = bytearray()
        for idx in range(0, len(data), 3):
            c1, c2, c3 = data[idx], data[idx+1], data[idx+2]
            v1 = (inv[0][0]*c1 + inv[0][1]*c2 + inv[0][2]*c3) % 256
            v2 = (inv[1][0]*c1 + inv[1][1]*c2 + inv[1][2]*c3) % 256
            v3 = (inv[2][0]*c1 + inv[2][1]*c2 + inv[2][2]*c3) % 256
            unmatrix.extend([v1, v2, v3])
        if pad > 0:
            unmatrix = unmatrix[:-pad]
        unxored = bytes([b ^ xor_k for b in unmatrix])
        return unxored[::-1].decode("utf-8")
    except Exception:
        return "❌ Sai mật mã VIP hoặc sai khóa ma trận 3x3!"
