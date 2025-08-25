

from Crypto.Cipher import Blowfish
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
from struct import pack, unpack

def encrypt_blowfish(plaintext: bytes, key: bytes):
	bs = Blowfish.block_size
	
	cipher = Blowfish.new(key, Blowfish.MODE_CBC)
	
	plen = bs - len(plaintext) % bs
	padding = [plen]*plen
	padding = pack('b'*plen, *padding)
	ciphertext = cipher.iv + cipher.encrypt(plaintext + padding)
	return ciphertext


def decrypt_blowfish(ciphertext: bytes, key: bytes) -> bytes:
    bs = Blowfish.block_size
    iv = ciphertext[:bs]  # Récupère le vecteur d'initialisation
    cipher = Blowfish.new(key, Blowfish.MODE_CBC, iv)
    decrypted = cipher.decrypt(ciphertext[bs:])
    
    # Enlève le padding
    plen = decrypted[-1]
    return decrypted[:-plen]

key = b'hello hello! '
plaintext = b'informations secretes '
print(f"Message original : {plaintext}")

encrypted = encrypt_blowfish(plaintext, key)
print(f"chffré (hex): {encrypted.hex()}")

decrypted = decrypt_blowfish(encrypted, key)
print(f"Déchiffré : {decrypted}")
