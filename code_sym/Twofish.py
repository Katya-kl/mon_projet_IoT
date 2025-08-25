from twofish import Twofish #le chiffreur (library)
from Crypto.Random import get_random_bytes# génère un vecteur d'initialisation (IV) aléatoire
from Crypto.Util.Padding import pad, unpad#ajoute ou enlève les octets pour que les blocs aient la bonne taille
from struct import pack, unpack

BLOCK_SIZE = 16  # Twofish utilise un bloc de 16 octets(128bits)

def pad(data):
    plen = BLOCK_SIZE - len(data) % BLOCK_SIZE
    padding = bytes([plen] * plen)
    return data + padding#on complète avec des octets ayant comme valeur la taille du padding. exp : si 3 octets manquent → on ajoute \x03\x03\x03

def unpad(data):
    plen = data[-1]
    return data[:-plen]#Inverse du padding : on lit la valeur du dernier octet et on la retire du message


def encrypt_twofish(plaintext: bytes, key: bytes) -> bytes:#Fonction qui chiffre un message plaintext avec une key, et renvoie le message chiffré
    t = Twofish(key.ljust(32, b'\0'))  # Twofish veut une clé de 16, 24 ou 32 octets, On complète la clé avec des \0 si elle est trop courte, pour obtenir 32 octets (clé maximale autorisée par Twofish)

    iv = get_random_bytes(BLOCK_SIZE)#On génère un IV aléatoire (16 octets), utilisé pour la 1ère itération du chiffrement en mode CBC.
    plaintext = pad(plaintext)#On ajoute du padding pour que le message ait une longueur multiple de 16 octets.

    ciphertext = b''
    previous = iv#previous va contenir le bloc précédent (au début, c’est l’IV)

    for i in range(0, len(plaintext), BLOCK_SIZE):
        block = plaintext[i:i+BLOCK_SIZE]#On parcourt le message par blocs de 16 octets
        xor_block = bytes([a ^ b for a, b in zip(block, previous)])#Mode CBC = chaque bloc est XOR avec le bloc chiffré précédent (ou IV au début)
        encrypted_block = t.encrypt(xor_block)
        ciphertext += encrypted_block
        previous = encrypted_block#On chiffre le résultat du XOR, on l’ajoute au ciphertext, et on met à jour previous

    return iv + ciphertext#On retourne l'IV + le message chiffré, car l’IV est nécessaire pour déchiffrer





def decrypt_twofish(ciphertext: bytes, key: bytes) -> bytes:
    t = Twofish(key.ljust(32, b'\0'))
    iv = ciphertext[:BLOCK_SIZE]
    ciphertext = ciphertext[BLOCK_SIZE:]#On extrait l’IV du début du message chiffré

    plaintext = b''
    previous = iv

    for i in range(0, len(ciphertext), BLOCK_SIZE):
        block = ciphertext[i:i+BLOCK_SIZE]
        decrypted_block = t.decrypt(block)
        xor_block = bytes([a ^ b for a, b in zip(decrypted_block, previous)])
        plaintext += xor_block
        previous = block#On déchiffre chaque bloc, puis on applique le XOR inverse avec le bloc précédent (comme en CBC). ici il n’existe pas encore de lib qui te donne
        															#Twofish.new(key, MODE_CBC, iv)

    return unpad(plaintext)

key = b'hello hello! '
plaintext = b'informations secretes '
print(f"Message original : {plaintext}")

encrypted = encrypt_twofish(plaintext, key)
print(f"chffré (hex): {encrypted.hex()}")

decrypted = decrypt_twofish(encrypted, key)
print(f"Déchiffré : {decrypted}")



#par contre je peux creer cette lib comme une fnct : 
#class TwofishCBC:
    #def __init__(self, key: bytes, iv: bytes):
        #self.key = key.ljust(32, b'\0')
        #self.iv = iv
        #self.block_size = 16
        #self.cipher = Twofish(self.key)
# puis ecrire : 
			#iv = get_random_bytes(16)
			#cbc = TwofishCBC(key, iv)
			#encrypted = cbc.encrypt(plaintext)
			#decrypted = cbc.decrypt(encrypted)