from Crypto.Cipher import DES
from Crypto.Random import get_random_bytes

# Générer une clé DES de 56 bits (7 octets)
des_key = get_random_bytes(8)  # DES nécessite 8 octets, mais on n'utilise que 7 octets pour la clé effective
des_key = des_key[:7]  # Utilisation des 56 bits (7 octets)

print("Clé DES:", des_key)
print("Longueur de la clé DES:", len(des_key) * 8, "bits") 