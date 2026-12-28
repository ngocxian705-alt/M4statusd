import time
import random
import uuid
import requests
from flask import Flask, jsonify
import urllib3
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

xK = bytes([52, 62, 33, 63, 68, 77, 70, 42, 52, 85, 43, 58, 84, 36, 46, 52])
xI = bytes([116, 114, 117, 49, 42, 101, 78, 33, 116, 73, 67, 46, 98, 125, 106, 126])

xLGU = "https://loginbp.ppmainecoonghj.com"
xCLU = "https://clientbp.ppmainecoonghj.com"
xOBB = "OB56"
xV = "1.135.3"


def vr(n):
    d = []
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        d.append(b)
        if not n:
            break
    return bytes(d)


def pb(F):
    p = bytearray()
    for f, v in F.items():
        if isinstance(v, dict):
            sub = pb(v)
            p.extend(vr((f << 3) | 2))
            p.extend(vr(len(sub)))
            p.extend(sub)
        elif isinstance(v, bool):
            p.extend(vr((f << 3) | 0))
            p.extend(vr(1 if v else 0))
        elif isinstance(v, int):
            p.extend(vr((f << 3) | 0))
            p.extend(vr(v))
        elif isinstance(v, str):
            d = v.encode()
            p.extend(vr((f << 3) | 2))
            p.extend(vr(len(d)))
            p.extend(d)
        elif isinstance(v, (bytes, bytearray)):
            d = bytes(v)
            p.extend(vr((f << 3) | 2))
            p.extend(vr(len(d)))
            p.extend(d)
    return bytes(p)


def rv(data, pos):
    r = 0
    s = 0
    while pos < len(data):
        b = data[pos]
        pos += 1
        r |= (b & 0x7F) << s
        if not (b & 0x80):
            break
        s += 7
    return r, pos


def parse(data):
    f = {}
    pos = 0
    n = len(data)
    while pos < n:
        try:
            k, pos = rv(data, pos)
        except Exception:
            break
        if k == 0:
            pos += 1
            continue
        fn = k >> 3
        wt = k & 7
        try:
            if wt == 0:
                v, pos = rv(data, pos)
            elif wt == 2:
                ln, pos = rv(data, pos)
                if ln < 0 or pos + ln > n:
                    break
                v = data[pos:pos + ln]
                pos += ln
            elif wt == 5:
                if pos + 4 > n:
                    break
                v = data[pos:pos + 4]
                pos += 4
            elif wt == 1:
                if pos + 8 > n:
                    break
                v = data[pos:pos + 8]
                pos += 8
            else:
                pos += 1
                continue
        except Exception:
            pos += 1
            continue
        f.setdefault(fn, []).append(v)
    return f


def enc(k, i, p):
    if isinstance(p, str):
        p = p.encode()
    return AES.new(k, AES.MODE_CBC, i).encrypt(pad(p, 16))


def dec(k, i, c):
    try:
        return unpad(AES.new(k, AES.MODE_CBC, i).decrypt(c), 16)
    except Exception:
        d = AES.new(k, AES.MODE_CBC, i).decrypt(c)
        if d:
            pl = d[-1]
            if 1 <= pl <= 16:
                return d[:-pl]
        return b""


def strip_prefix(b):
    if len(b) <= 64:
        return b
    try:
        if 8 in parse(b):
            return b
    except Exception:
        pass
    try:
        if 8 in parse(b[64:]):
            return b[64:]
    except Exception:
        pass
    return b[64:]


def xOuTh(uid, pwd):
    H = {
        "User-Agent": "GarenaMSDK/4.0.42(Redmi 2404ARN45A ;Android 13;en;IN;app 2.132.0 2019118721;)",
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "Connection": "Keep-Alive",
    }
    try:
        R = requests.post(
            "https://100067.connect.garena.com/oauth/guest/token/grant",
            headers=H,
            data={
                "uid": uid,
                "password": pwd,
                "response_type": "token",
                "client_type": "2",
                "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
                "client_id": "100067",
            },
            verify=False,
            timeout=15,
        )
    except Exception as e:
        print(f"oauth err={e}")
        return None
    if R.status_code != 200:
        return None
    J = R.json()
    data = J.get("data", J)
    if "access_token" not in data or "open_id" not in data:
        return None
    return {"access_token": data["access_token"], "open_id": data["open_id"]}


def xPyL(at, oi):
    P = {
        3: time.strftime("%Y-%m-%d %H:%M:%S"),
        4: "free fire",
        5: 1,
        7: xV,
        8: "Android OS 9 / API-28 (PQ3A.190605.09022056/3793265)",
        9: "Handheld",
        10: "Verizon",
        11: "WIFI",
        12: 1280,
        13: 720,
        14: "240",
        15: "x86-64 SSE3 SSE4.1 SSE4.2 AVX | 2865 | 4",
        16: 7971,
        17: "Adreno (TM) 750",
        18: "OpenGL ES 3.1 v1",
        19: f"Google|{uuid.uuid4()}",
        20: f"{random.randint(103, 223)}.{random.randint(10, 250)}.{random.randint(10, 250)}.{random.randint(10, 250)}",
        21: "en",
        22: oi,
        23: "4",
        24: "Handheld",
        25: "Xiaomi 2210132C",
        26: "ME",
        29: at,
        30: 1,
        41: "Verizon",
        42: "WIFI",
        57: "7428b253defc164018c604a1ebbfebdf",
        60: 51606,
        61: 48000,
        62: 2519,
        63: 726,
        64: 24030,
        65: 28234,
        66: 50282,
        67: 51606,
        73: 2,
        74: "/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/lib/arm64",
        76: 1,
        77: "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/base.apk",
        78: 3,
        79: 2,
        81: "64",
        83: "2019121489",
        85: 3,
        86: "OpenGLES2",
        87: 4095,
        88: 4,
        92: 7210,
        93: "android",
        94: "KqsHT60SZJ2vbUIUIKXlL1vAhOPCowY+c96F3FQ1xVV6FLAULrqvG8rcurMU2tygUYH9ae+rcUYyH9rNoJ/pdHo7KP0=",
        95: 21111207,
        96: '{"cur_rate":null,"support_etc2":false}',
        97: 1,
        99: "4",
        100: "4",
        102: bytes.fromhex("42501612005d5e004a570f445e07160e4a6e0f020f5d0f7d5c0f7c0b535d6d0f0262"),
        104: 43321,
        105: 1,
        106: "https://dl.ak.freefiremobile.com/live/ABHotUpdates/|https://core-ak.freefiremobile.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685",
        107: "1.108e74e66cea27d2",
        108: bytes.fromhex(
            "47475245010101007a020000cff8833a5bee5906e5491c638e6fa114a744e3e5e131eac82310a768847fb8358a817489c1945625a1344568c754ead36f88f25313b5749eecaaaa3a81f91d6bf2efab57aec61f459261933d46ac0835f156906845d2bf0a36bc2dcbfaecd52f398451f027a960103c56929296c279bb428a2fb877d51a453853da6dae08a5cf7177ff990b78adcf8e13e4ec37ba9d6573f3fcbb33f24c455cdf062fec3ff9c2f920dbec40bd27f1703dbf258c6a335cfcc6a1da0ea6d8f1398c3c30cb71664fda515b81ea574bd5e9d17e0f4893a1fcbc9ad0397476ae29c6181d6bdaaef5139dda6120f23ba15654edbbf9b656ad8892debe8e2ca14be60c59ef8e02af8521c3fc7b6ca72be69a0124992a6149ce372031053a0de911d0b69fdab5eb3111e7bca4214ec70c770dce025496730de0e0674e3a9574872596193b399aa4ac78a77ba91499bb9eddd50d5bb76b74ed9bb34ffddfad145caa8c627e09b1b9845c71a38bc4b8551d706a8bcb7906a1db46a8e28b93110e64aafe19c65fca22871b347a1bb1274ef34aa3dca5a13538039969970023565968470f021627f84062e8d6a86a527fd61e8bf0e5fe6a76a06bf338f4369ab0ebe1f1968d814ced7504ccc7fe6af86bb1eb3a2e243ededc38d72b41b414c398500d3132147b991c589cd1096b1d3d777c2cfae8076f044e1812cdfc645af4eeacaa57ebc8636ae5390c52b7206754ed5674b94cdf124878f56682cfc10b4c9c2695a74afb63a47b106ad76688cf936554d9dca3bcf20da3c5f52842dc7449c32c4323bb748753eb5839303c482e3b25471ab4f75c507354a478f1f0c6cab601d4e63653c5bc756dd5cd687d47b0825bda0b728faef36a9db60cd2e8e2dfe001a94fc5f7773117c13ca7d97ea3578ef3933ce6db8f5394665aebebd4ea34b7e009744519255da18e0e8c11cd3e54"
        ),
    }

    H = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": str(int(time.time())),
        "Authorization": "Bearer ",
        "X-GA": "v1 1",
        "ReleaseVersion": xOBB,
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
    }

    try:
        R = requests.post(
            f"{xLGU}/MajorLogin",
            headers=H,
            data=enc(xK, xI, pb(P)),
            verify=False,
            timeout=20,
        )
    except Exception as e:
        print(f"jwt err={e}")
        return None

    print(f"JWT status={R.status_code} len={len(R.content)}")
    if R.status_code not in (200, 201) or not R.content:
        return None

    body = R.content
    for off in range(0, min(200, max(1, len(body) - 32))):
        f = parse(body[off:])
        j = f.get(8, [None])[0]
        if isinstance(j, (bytes, bytearray)) and len(j) > 100 and bytes(j[:3]) == b"eyJ":
            try:
                return bytes(j).decode()
            except Exception:
                pass

    try:
        d = dec(xK, xI, body)
        f = parse(d)
        j = f.get(8, [None])[0]
        if isinstance(j, (bytes, bytearray)):
            return bytes(j).decode()
    except Exception:
        pass

    return None


def enc_id(x):
    val = int(x)
    return vr(val).hex()


def print_msg(content, status):
    print(f"Status => {status}")
    if not content:
        print("Msg => empty")
        return
    try:
        txt = content.decode("utf-8").strip()
        if txt and txt.isprintable():
            print(f"Msg => {txt}")
            return
    except Exception:
        pass
    try:
        d = dec(xK, xI, content)
        f = parse(d)
        if not f:
            print("Msg => empty_protobuf")
            return
        for fn, vals in f.items():
            for v in vals:
                if isinstance(v, (bytes, bytearray)):
                    try:
                        print(f"  [{fn}] => {bytes(v).decode()}")
                    except Exception:
                        print(f"  [{fn}] => {bytes(v).hex()}")
                else:
                    print(f"  [{fn}] => {v}")
        return
    except Exception:
        pass
    print(f"Msg => hex={content.hex()[:120]}")


def send_friend(target, token):
    H = {
        "Expect": "100-continue",
        "Authorization": f"Bearer {token}",
        "X-Unity-Version": "2018.4.11f1",
        "X-GA": "v1 1",
        "ReleaseVersion": xOBB,
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; SM-A305F Build/RP1A.200720.012)",
        "Host": xCLU.split("//", 1)[1].split("/", 1)[0],
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
    }
    D = bytes.fromhex("08c8b5cfea1810" + enc_id(target) + "18012008")
    try:
        R = requests.post(
            f"{xCLU}/RequestAddingFriend",
            headers=H,
            data=enc(xK, xI, D),
            verify=False,
            timeout=15,
        )
        print_msg(R.content, R.status_code)
        return R.status_code == 200
    except Exception as e:
        print("Status => ERR")
        print(f"Msg => {e}")
        return False


def remove_friend(target, token):
    H = {
        "Expect": "100-continue",
        "Authorization": f"Bearer {token}",
        "X-Unity-Version": "2018.4.11f1",
        "X-GA": "v1 1",
        "ReleaseVersion": xOBB,
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; SM-A305F Build/RP1A.200720.012)",
        "Host": xCLU.split("//", 1)[1].split("/", 1)[0],
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
    }
    D = bytes.fromhex("08" + enc_id(target) + "1001")
    try:
        R = requests.post(
            f"{xCLU}/RemoveFriend",
            headers=H,
            data=enc(xK, xI, D),
            verify=False,
            timeout=15,
        )
        print_msg(R.content, R.status_code)
        return R.status_code == 200
    except Exception as e:
        print("Status => ERR")
        print(f"Msg => {e}")
        return False


app = Flask(__name__)


@app.get("/api/friend/<login_uid>/<password>/<target_uid>/<action>")
def friend_api(login_uid, password, target_uid, action):
    # URL:
    # /api/friend/LOGIN_UID/PASSWORD/TARGET_UID/add
    # /api/friend/LOGIN_UID/PASSWORD/TARGET_UID/remove
    if not login_uid.isdigit() or not target_uid.isdigit():
        return jsonify({"success": False, "error": "UID must contain digits only"}), 400

    if action not in ("add", "remove"):
        return jsonify({"success": False, "error": "action must be add or remove"}), 400

    acc = xOuTh(login_uid, password)
    if not acc:
        return jsonify({"success": False, "error": "Login failed"}), 401

    jwt = xPyL(acc["access_token"], acc["open_id"])
    if not jwt:
        return jsonify({"success": False, "error": "Game login failed"}), 502

    if action == "add":
        ok = send_friend(target_uid, jwt)
    else:
        ok = remove_friend(target_uid, jwt)

    return jsonify({
        "success": bool(ok),
        "action": action,
        "login_uid": login_uid,
        "target_uid": target_uid,
        "message": "Request completed" if ok else "Request failed"
    }), (200 if ok else 502)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
