from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

# Générer une clé AES de 128, 192 et 256 bits
aes_key_128 = get_random_bytes(16)  # AES-128 : 16 octets = 128 bits
aes_key_192 = get_random_bytes(24)  # AES-192 : 24 octets = 192 bits
aes_key_256 = get_random_bytes(32)  # AES-256 : 32 octets = 256 bits

print("Clé AES-128:", aes_key_128)
print("Longueur de la clé AES-128:", len(aes_key_128) * 8, "bits")  # Afficher la longueur en bits
print("Clé AES-192:", aes_key_192)
print("Longueur de la clé AES-192:", len(aes_key_192) * 8, "bits")
print("Clé AES-256:", aes_key_256)
print("Longueur de la clé AES-256:", len(aes_key_256) * 8, "bits")