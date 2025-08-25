from Crypto.PublicKey import ECC
from Crypto.Protocol.KDF import HKDF
from Crypto.Hash import SHA256
from Crypto.Signature import DSS
from twofish import Twofish
from Crypto.Random import get_random_bytes
import os




def generate_keys():
    # Générer une clé privée basée sur la courbe P-256 ,très utilisée et sécurisée
    private_key = ECC.generate(curve='P-256')
    public_key = private_key.public_key()
    # Exporter les clés au format PEM
    private_pem = private_key.export_key(format='PEM')
    public_pem = public_key.export_key(format='PEM')#Convertit la clé publique en texte PEM (lisible et standardisé), un format texte très utilisé pour stocker des clés cryptographiques

    # Sauvegarder la clé privée
    with open('ECC_privkey.pem', 'wt') as f:
        f.write(private_pem)

    # Sauvegarder la clé publique
    with open('ECC_pubkey.pem', 'wt') as f:
        f.write(public_pem)

        print(" Clés ECC générées.")


def load_ecc_keys():
    with open('ECC_pubkey.pem', 'rt') as f:
        pubkey = ECC.import_key(f.read())

    with open('ECC_privkey.pem', 'rt') as f:
        privkey = ECC.import_key(f.read())

    #print(f"\nClé publique (PEM) :\n{pubkey.export_key(format='PEM')}")
    #print(f"\nClé privée (PEM) :\n{privkey.export_key(format='PEM')}")

    return pubkey, privkey

# -------- ECDH pour dériver une clé symétrique
def derive_shared_key(privkey, peer_pubkey):#transforme le résultat en clé symétrique grâce à HKDF  
    shared_point = privkey.d * peer_pubkey.pointQ  # ECDH: d * Q... "peer_pubkey"la clé publique ECC de l’autre personne (un point sur la courbe),
    x_bytes = int(shared_point.x).to_bytes(32, byteorder='big')#On prend juste x, on le transforme en suite d’octets (bytes) car on ne peut pas l’utiliser tel quel pour chiffrer.
    return HKDF(x_bytes, 32, b'', SHA256)
    #C’est une fonction spéciale qui transforme un secret brut en une clé symétrique utilisable

    

#--------------chiffrement-Twofish------------
BLOCK_SIZE = 16

def pad(data: bytes) -> bytes:
    padding_len = BLOCK_SIZE - len(data) % BLOCK_SIZE#Elle calcule combien d’octets il manque pour atteindre un bloc complet.
    return data + bytes([padding_len] * padding_len)#Puis elle ajoute ce nombre d’octets, chaque octet contenant la valeur du nombre d’octets ajoutés (standard PKCS#7).

def unpad(data: bytes) -> bytes:
    padding_len = data[-1]
    return data[:-padding_len]#Elle lit la valeur du dernier octet (qui donne la taille du padding),retire autant d’octets depuis la fin(après le déchiffrement) 



# -------- Chiffrement----------------------------------
def encrypt(file_path, public_key, private_key):
    print("\n Chiffrement du fichier...")
    key = derive_shared_key(private_key, public_key)  # Twofish accepte 16, 24 ou 32 octets – ici on choisit 32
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


    


    #signature pour le fichier 
    hash_obj = SHA256.new(key)
    signer = DSS.new(private_key, 'fips-186-3')
    signature = signer.sign(hash_obj)
    #D'abord calculer le hash.
    #Ensuite, utiliser un objet DSS pour générer la signature.
    #Cela suit strictement le standard FIPS 186-3, utilisé pour ECC.
    with open("key_shared.bin", "wb") as f:
        f.write(key)

    with open("signature.bin", "wb") as f:
        f.write(signature)

    print(" Fichier chiffré et signature générée.")


#------------------------------------------#dechiffrement-------------------------------
def decrypt(file_path, public_key, private_key):
    print("\n Déchiffrement...")

    # Simuler un partage de clé via ECDH pour démonstration
    shared_key = derive_shared_key(private_key, public_key)

    try: 
        with open("key_shared.bin", "rb") as key_file:
            encrypted_key = key_file.read()
            print(f"Clé chiffrée lue")
        
        with open("signature.bin", "rb") as f:
            signature = f.read()
            print(f"Signature lue")

    except FileNotFoundError:
        print(" Fichiers de clé ou signature manquants.")
        return

            # Déchiffrement de la clé Twofish
    
    with open("key_shared.bin", "rb") as f:
        key = f.read()
    print(" clé Twofish dechiffrée ")
          

    # --- Vérifier la signature ---------------

    hash_obj = SHA256.new(key)
    verifier = DSS.new(public_key, 'fips-186-3')
    try:
        verifier.verify(hash_obj, signature)
        print(" Signature valide.")
    except ValueError:
        print(" Signature invalide.")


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

    
        with open(file_path.replace('.enc', '.dec'), 'wb') as output_file:
            output_file.write(unpad(plaintext))

        print(" Fichier déchiffré avec succès.")
    except Exception:
        print(" Erreur de déchiffrement – Fichier corrompu / mauvaise clé.")

#----------------------fichier------------

if not os.path.exists("ecc_pubkey.pem") or not os.path.exists("ecc_privkey.pem"):
    generate_keys()
    
    print(" Génération des clés ECC...")
public_key, private_key = load_ecc_keys()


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