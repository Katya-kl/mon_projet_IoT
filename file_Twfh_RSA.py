from twofish import Twofish
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import os
import rsa
from rsa import newkeys

#-----------RSA-gereration-clé---------------

def generate_keys():
    (pubkey, privkey)= rsa.newkeys(2048)

    #Sauvegarder une clé privée dans un fichier
    with open('rsa_pubkey.pem', 'wb') as f:
        f.write(pubkey.save_pkcs1('PEM'))#Convertit la clé privée (privkey) en format PKCS#1 et en encodage PEM

    with open('rsa_privkey.pem', 'wb') as f:
        f.write(privkey.save_pkcs1('PEM'))  


def load_keys():
    # Chargement de la clé publique
    with open('rsa_pubkey.pem', 'rb') as f:
        pubkey = rsa.PublicKey.load_pkcs1(f.read())

    # Chargement de la clé privée
    with open('rsa_privkey.pem', 'rb') as f:
        privkey = rsa.PrivateKey.load_pkcs1(f.read())

    # Vérification du contenu des clés
    print(f"Clé publique chargée: {pubkey}")
    print(f"Clé privée chargée: {privkey}")

    return pubkey, privkey

#--------------chiffrement-Twofish------------
BLOCK_SIZE = 16

def pad(data: bytes) -> bytes:
    padding_len = BLOCK_SIZE - len(data) % BLOCK_SIZE#Elle calcule combien d’octets il manque pour atteindre un bloc complet.
    return data + bytes([padding_len] * padding_len)#Puis elle ajoute ce nombre d’octets, chaque octet contenant la valeur du nombre d’octets ajoutés (standard PKCS#7).

def unpad(data: bytes) -> bytes:
    padding_len = data[-1]
    return data[:-padding_len]#Elle lit la valeur du dernier octet (qui donne la taille du padding),retire autant d’octets depuis la fin(après le déchiffrement) 



#-------------------------# Chiffrement du fichier----------------------------------------------------
def encrypt(file_path, public_key, private_key):
    key = get_random_bytes(32)  # Twofish accepte 16, 24 ou 32 octets – ici on choisit 32
    #with open("ma_cle.key", "wb") as key_file:
        #key_file.write(key)
        #print("Clé Twofish:", key)

    print("Clé TWh  générée et sauvegardée.")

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


    #chiffrement de la clé twofish avec la clé publique rsa
    encrypted_key = rsa.encrypt(key, public_key)
    with open("key_encrypted_rsa.bin", "wb") as f:
        f.write(encrypted_key)
        print(" Fichier chiffré avec succès.")
        print(f"Clé chiffrée : {encrypted_key}")


    #signature pour le fichier 


    signature = rsa.sign(key, private_key, 'SHA-256')#calcule le hach(empreinte) avec SHA-256, puis chiffre ce hash avec la clé privée
    with open("signature.bin", "wb") as f:
        f.write(signature)



#------------------------------------------#dechiffrement-------------------------------
def decrypt(file_path, public_key, private_key):
    try: 
        with open("key_encrypted_rsa.bin", "rb") as key_file:
            encrypted_key = key_file.read()
            print(f"Clé chiffrée lue")
        
        with open("signature.bin", "rb") as f:
            signature = f.read()
            print(f"Signature lue")

    except FileNotFoundError:
        print(" Fichiers de clé ou signature manquants.")
        return

            # Déchiffrement de la clé Twofish
    
    key = rsa.decrypt(encrypted_key, private_key)
    print(" clé Twofish dechiffrée ")
          

    # --- Vérifier la signature ---------------
    try:
        rsa.verify(key, signature, public_key)
        print(" Signature vérifiée avec succès.")
    except:
        print(" Signature invalide.")
        return


    cipher = Twofish(key)#Une fois la clé Twofish obtenue,creation d'un objet Twofish qui sera utilisé pour déchiffrer le fichier.


    # --------------------------- Déchiffrer le fichier------------------------
    try:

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

    
        #plaintext = unpad(plaintext)
        with open(file_path, 'wb') as output_file:
            output_file.write(plaintext)
        print(" Fichier déchiffré avec succès.")
    except Exception:
        print(" Erreur de déchiffrement – Fichier corrompu / mauvaise clé.")



#----------------------fichier------------

if not os.path.exists("rsa_pubkey.pem") or not os.path.exists("rsa_privkey.pem"):
    generate_keys()
    public_key, private_key = load_keys()
    print(" Génération des clés RSA...")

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
        encrypt(file_path, public_key, private_key)
    else:
        decrypt(file_path, public_key, private_key)



