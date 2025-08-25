import rsa 
import hashlib

def generate_keys():
	(pubkey, privkey)= rsa.newkeys(1024)

	#Sauvegarder une clé privée dans un fichier
	with open('pubkey.pem', 'wb') as f:
		f.write(pubkey.save_pkcs1('PEM'))#Convertit la clé privée (privkey) en format PKCS#1 et en encodage PEM

	with open('privkey.pem', 'wb') as f:
		f.write(privkey.save_pkcs1('PEM'))


def load_keys():
	with open('pubkey.pem', 'rb') as f:
		pubkey= rsa.PublicKey.load_pkcs1(f.read())

	with open('privkey.pem', 'rb') as f:
		privkey= rsa.PrivateKey.load_pkcs1(f.read())

	return pubkey, privkey


def encrypt(msg, key):
	return rsa.encrypt(msg.encode('ascii'), key)


def decrypt(ciphertext, key):
	try:
		return rsa.decrypt(ciphertext, key).decode('ascii')
	except:
		return False

# Signature (ça fait automatiquement le hash + signature)
#la fonction rsa.sign() fait le hachage + l’opération RSA. pas besoin de hacher manuellement dans ce cas, comme 
# hached= hashlib.sh1(message).digest() x x
def sign_sha1(msg, key):
	return rsa.sign(msg.encode('ascii'), key, 'SHA-1')#hachage (signe) du message avec la cle,Crée une signature numérique du message avec SHA-1.
													  #La fonction rsa.sign() fait automatiquement :

														#Hachage du message avec SHA-1.

														#Signature RSA de ce hash.



def verify_sha1(msg, signaure, key):#le message, la signature a verifier.Vérifie si la signature correspond au message haché avec SHA-1.
	try:
		return rsa.verify(msg.encode('ascii'), signature, key) == 'SHA-1'
	except:
		return False


generate_keys()
pubkey, privkey = load_keys()


message =input('Entrez le message:')
ciphertext = encrypt(message, pubkey)


signature = sign_sha1(message, privkey)#ici en vrai on chiffre la clé symetriuqe avec la quelle on a chiffré le message 

plaintext= decrypt(ciphertext, privkey)

print(f'ciphertext:{ciphertext}')
print(f'signature: {signature}')

if plaintext:
	print(f'plain text:{plaintext}')

else:
	print(f'ne peut pas etre dechiffrer')


if verify_sha1(plaintext, signature, pubkey):
	print('signature verify')
else: 
	print('ne peut pas verifier le message')
