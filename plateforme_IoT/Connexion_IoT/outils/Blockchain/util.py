from hashlib import sha256

def hash256(data: bytes) -> bytes:
    return sha256(data).digest()

def updatehash(*args) -> bytes:
    h = sha256()
    hashing_text = "".join(str(arg) for arg in args)
    h.update(hashing_text.encode('utf-8'))
    return h