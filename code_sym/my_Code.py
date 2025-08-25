from Crypto.Cipher import DES3
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad

def generate_3DES_clés():
    # Le 3DES nécessite une clé de 24 octets (192 bits)
    cle = get_random_bytes(24)
    return cle

def print_key(key):
   # print("Clé générée (en hexadécimal) :")
    print(key.hex())

# Générer et afficher de une clé 3DES
cle = generate_3DES_clés()
print_key(cle)
#  utilisation de cette clé pour le chiffrement avec 3DES
# creation de l'objet cipher pour le chiffrement 3DES en mode ECB
cipher = DES3.new(cle, DES3.MODE_ECB)

## Compléter les données pour que la longueur soit un multiple de 8 octets (24 octets ici)
# Exemple de chiffrement d'un message
data = "Bien recu merci !".encode('utf-8')
# Appliquer le padding pour que la longueur soit un multiple de 8 octets
padded_data = pad(data, DES3.block_size)  # 3DES utilise des blocs de 8 octets
ciphertext = cipher.encrypt(padded_data)  # 3DES nécessite des blocs de 8 octets (24 octets pour 3DES)
print("Bien recu merci !(en hexadécimal) :")
print(ciphertext.hex())
  