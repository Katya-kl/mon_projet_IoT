from twofish import Twofish
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import os

BLOCK_SIZE = 16

def pad(data: bytes) -> bytes:
    padding_len = BLOCK_SIZE - len(data) % BLOCK_SIZE
    return data + bytes([padding_len] * padding_len)

def unpad(data: bytes) -> bytes:
    padding_len = data[-1]
    return data[:-padding_len]

def encrypt(file_path):
    key = get_random_bytes(32)  # Twofish accepte 16, 24 ou 32 octets – ici on choisit 32
    with open("ma_cle.key", "wb") as key_file:
        key_file.write(key)
        print("Clé Twofish:", key)

    #print("Clé  générée et sauvegardée.")

    iv = get_random_bytes(BLOCK_SIZE)
    #obtenir de cette clé
    cipher = Twofish(key)
    # Lire le fichier et chiffrer son contenu
    with open(file_path, 'rb') as input_file:# Ouvrir le fichier en mode binaire 
        plaintext = input_file.read()# Lire les données du fichier

    plaintext = pad(plaintext)

    ciphertext = b''
    prev = iv

    for i in range(0, len(plaintext), BLOCK_SIZE):
        block = plaintext[i:i + BLOCK_SIZE]
        xor_block = bytes([a ^ b for a, b in zip(block, prev)])
        encrypted_block = cipher.encrypt(xor_block)
        ciphertext += encrypted_block
        prev = encrypted_block

    with open(file_path, 'wb') as output_file:
        output_file.write(iv + ciphertext)

    print(" Fichier chiffré avec succès.")

def decrypt(file_path):
    with open("ma_cle.key", "rb") as key_file:
        key = key_file.read()

    cipher = Twofish(key)

    with open(file_path, 'rb') as input_file:
        data = input_file.read()

    iv = data[:BLOCK_SIZE]
    ciphertext = data[BLOCK_SIZE:]

    plaintext = b''
    prev = iv

    for i in range(0, len(ciphertext), BLOCK_SIZE):
        block = ciphertext[i:i + BLOCK_SIZE]
        decrypted_block = cipher.decrypt(block)
        xor_block = bytes([a ^ b for a, b in zip(decrypted_block, prev)])
        plaintext += xor_block
        prev = block

    try:
        plaintext = unpad(plaintext)
        with open(file_path, 'wb') as output_file:
            output_file.write(plaintext)
        print(" Fichier déchiffré avec succès.")
    except Exception:
        print(" Erreur lors du déchiffrement – Fichier corrompu ou mauvaise clé.")

# --------------------------------------

while True:
    print('\nChoisissez une opération :\n\t1 - Chiffrer un fichier\n\t2 - Déchiffrer un fichier')
    choice = input('Votre choix : ').strip()

    if choice not in ['1', '2']:
        break

    file_path = input('Chemin du fichier : ')#.strip()

    #if not os.path.isfile(file_path):
        #print(" Le fichier n'existe pas.")
        #continue

    if choice == '1':
        encrypt(file_path)
    else:
        decrypt(file_path)



        #2. CBC – Cipher Block Chaining :
#Un mode de fonctionnement. Au lieu de chiffrer chaque bloc séparément :

#Il prend le bloc précédent chiffré et le mélange avec le bloc courant.

#Le tout est plus sécurisé. Mais pour démarrer, il faut un IV (vecteur d'initialisation).

#3. IV – Initialisation Vector :
#Un bloc de 16 octets aléatoires (comme une graine) ajouté au début du fichier chiffré. Il permet de rendre chaque chiffrement unique, même si on chiffre deux fois le même fichier.

#4. pad et unpad :
#Twofish fonctionne par blocs de 16 octets. Si ton texte ne tombe pas juste (ex: 22 octets), on ajoute du remplissage.
#Ce remplissage est retiré après le déchiffrement (unpad).


