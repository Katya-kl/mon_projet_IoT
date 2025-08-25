
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from secrets import token_bytes

key = token_bytes(16)

def encrypt(msg):
    cipher = AES.new(key, AES.MODE_EAX)  # Créer un objet de chiffrement en mode EAX
    nonce = cipher.nonce  # Le nonce est généré automatiquement lors de la création du chiffreur
    ciphertext, tag = cipher.encrypt_and_digest(msg.encode('utf-8'))  # Chiffrement et génération du tag
    return nonce, ciphertext, tag  # Retourner nonce, ciphertext et tag

def decrypt(nonce, ciphertext, tag):
	cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
	plaintext = cipher.decrypt(ciphertext)
	try: #ici on veut verifier si notre messagea ete manipulé ou pas donc on verifie le tag
		cipher.verify(tag)
		return plaintext.decode('utf-8')
	except:
		return False

nonce, ciphertext, tag=encrypt(input('enter a message:'))
plaintext = decrypt(nonce, ciphertext, tag)

print(f'cipher text:{ciphertext}')
if not plaintext:
	print(f'message corrompu')
else:
	print(f'plain text:{plaintext}')
