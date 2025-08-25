from Crypto.PublicKey import ECC
from Crypto.Protocol.KDF import HKDF
from Crypto.Hash import SHA256
from Crypto.Signature import DSS
from twofish import Twofish
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
from outils.Blockchain.blockchain_inst import blockchain
from outils.Blockchain.json_manager import save_blockchain_to_json, load_blockchain_from_json_file 
import os

# Chargement de la blockchain existante (ou création si fichier inexistant)
blockchain = load_blockchain_from_json_file()

# Répertoires centralisés pour organiser les fichiers
DOSSIERS = {
    "cles": os.path.join(os.path.dirname(__file__), "docs_fichiers"),
    "chiffres": os.path.join(os.path.dirname(__file__), "docs_fichiers", "fichiers_chiffres"),
    "signatures": os.path.join(os.path.dirname(__file__), "docs_fichiers", "signatures"),
    "dechiffres": os.path.join(os.path.dirname(__file__), "docs_fichiers", "fichiers_dechiffres"),
}

# Assure-toi que tous les sous-dossiers existent
for chemin in DOSSIERS.values():
    os.makedirs(chemin, exist_ok=True)

def generate_keys(objet_name):
    dossier = DOSSIERS["cles"]
    os.makedirs(dossier, exist_ok=True)

    priv_path = os.path.join(dossier, f"{objet_name}_privkey.pem")
    pub_path = os.path.join(dossier, f"{objet_name}_pubkey.pem")

    if os.path.exists(priv_path) and os.path.exists(pub_path):
        print(f"[INFO] Clés déjà existantes pour {objet_name}, génération ignorée.")
        return

    private_key = ECC.generate(curve='P-256')
    public_key = private_key.public_key()

    with open(priv_path, 'wt') as f:
        f.write(private_key.export_key(format='PEM'))

    with open(pub_path, 'wt') as f:
        f.write(public_key.export_key(format='PEM'))

    print(f"[OK] Clés ECC générées pour {objet_name}")

    return public_key, private_key

def load_ecc_keys(objet_name):
    dossier = dossier = DOSSIERS["cles"]
    pub_path = os.path.join(dossier, f"{objet_name}_pubkey.pem")
    priv_path = os.path.join(dossier, f"{objet_name}_privkey.pem")

    with open(pub_path, 'rt') as f:
        pubkey = ECC.import_key(f.read())

    with open(priv_path, 'rt') as f:
        privkey = ECC.import_key(f.read())

    return pubkey, privkey

    

# -------- ECDH pour dériver une clé symétrique
def derive_shared_key(privkey, pubkey):#transforme le résultat en clé symétrique grâce à HKDF  
    shared_point = privkey.d * pubkey.pointQ  # ECDH: d * Q... "pubkey"la clé publique ECC de l’autre personne (un point sur la courbe),
    x_bytes = int(shared_point.x).to_bytes(32, byteorder='big')#On prend juste x, on le transforme en suite d’octets (bytes) car on ne peut pas l’utiliser tel quel pour chiffrer.
    return HKDF(x_bytes, 32, b'', SHA256)
    #C’est une fonction spéciale qui transforme un secret brut en une clé symétrique utilisable

    

#----------------------------------------------chiffrement-Twofish--------------------------------------------
BLOCK_SIZE = 16

def pad(data: bytes) -> bytes:
    padding_len = BLOCK_SIZE - len(data) % BLOCK_SIZE#Elle calcule combien d’octets il manque pour atteindre un bloc complet.
    return data + bytes([padding_len] * padding_len)#Puis elle ajoute ce nombre d’octets, chaque octet contenant la valeur du nombre d’octets ajoutés (standard PKCS#7).

def unpad(data: bytes) -> bytes:
    padding_len = data[-1]
    return data[:-padding_len]#Elle lit la valeur du dernier octet (qui donne la taille du padding),retire autant d’octets depuis la fin(après le déchiffrement) 


# ---------------- Chiffrement----------------------------------
def encrypt(file_path, public_key, private_key, sender_name="a", receiver_name="b"):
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

    base_name = os.path.splitext(os.path.basename(file_path))[0]
    original_ext = os.path.splitext(file_path)[1]
    enc_filename = f"{base_name}_{sender_name}_{receiver_name}.enc{original_ext}"
    enc_path = os.path.join(DOSSIERS["chiffres"], enc_filename)

    with open(enc_path, 'wb') as output_file:
        output_file.write(iv + ciphertext)

    #with open(enc_filename, 'wb') as output_file:
     #   output_file.write(iv + ciphertext)


    


    #----signature pour le fichier------- 
    hash_obj = SHA256.new(iv + ciphertext)
    signer = DSS.new(private_key, 'fips-186-3')
    signature = signer.sign(hash_obj)
    #D'abord calculer le hash.
    #Ensuite, utiliser un objet DSS pour générer la signature.
    #Cela suit strictement le standard FIPS 186-3, utilisé pour ECC.


    sig_filename = f"{base_name}_{sender_name}_{receiver_name}_sig.bin"
    sig_path = os.path.join(DOSSIERS["signatures"], sig_filename)
    with open(sig_path, "wb") as f:
        f.write(signature)

    print(" Fichier chiffré et signature générée.")
    return enc_path


#------------------------------------------#dechiffrement-------------------------------
def decrypt(file_path, public_key, private_key, sender_name="a", receiver_name="b"):
    print("\n Déchiffrement du fichier ...")

    
    

    # Nom de base du fichier
    filename_only = os.path.splitext(os.path.basename(file_path))[0]  # photo_Ordi_katia_Ordi_acensi
    base_name = filename_only.rsplit(f"_{sender_name}_{receiver_name}", 1)[0]# extraire le nom du fichier, exp: nom IoT.txt => base_name: IoT

    # Noms personnalisés des fichiers de clé et signature
    #key_filename = f"{base_name}_{sender_name}_{receiver_name}_key.bin"
    sig_filename = f"{base_name}_{sender_name}_{receiver_name}_sig.bin"

    #key_path = os.path.join(DOSSIERS["cles_sym"], key_filename)
    sig_path = os.path.join(DOSSIERS["signatures"], sig_filename)

    try: 
        with open(sig_path, "rb") as f:
            signature = f.read()
            print(f"Signature lue")

    except FileNotFoundError:
        print(" signature manquante")
        return

    #-------------------------------Re-génération de la clé via ECDH---------------------
    key = derive_shared_key(private_key, public_key)
    cipher = Twofish(key)#Une fois la clé Twofish obtenue,creation d'un objet Twofish qui sera utilisé pour déchiffrer le fichier.

    # ----------------------- Déchiffrer le fichier------------------------------------------------
    try:

        with open(file_path, 'rb') as input_file:
            data = input_file.read()

        iv = data[:BLOCK_SIZE]
        ciphertext = data[BLOCK_SIZE:]


        # -------------------- Vérifier la signature ---------------

        hash_obj = SHA256.new(data)
        verifier = DSS.new(public_key, 'fips-186-3')
        try:
            verifier.verify(hash_obj, signature)
            print(" Signature valide.")
        except ValueError:
            print(" Signature invalide.")
            return

        # Déchiffrement CBC "manuel"
        plaintext = b''
        prev = iv

        for i in range(0, len(ciphertext), BLOCK_SIZE):
            block = ciphertext[i:i + BLOCK_SIZE]
            decrypted_block = cipher.decrypt(block)
            xor_block = bytes([a ^ b for a, b in zip(decrypted_block, prev)])
            plaintext += xor_block
            prev = block


        #print(f"Dernier octet du texte déchiffré (valeur du padding) : {plaintext[-1]}")
        plaintext = unpad(plaintext)

        filename_parts = os.path.basename(file_path).split(".")
        if len(filename_parts) >= 3 and filename_parts[-2] == "enc":
            ext = "." + filename_parts[-1]  # .jpg
        else:
            ext = ""

        output_file = base_name + "_dechiffre"+ ext
        output_path = os.path.join(DOSSIERS["dechiffres"], output_file)
        with open(output_path, 'wb') as f:
            f.write(plaintext)

        print(" Fichier déchiffré avec succès.")

    except Exception as e:
        print(f" Erreur de déchiffrement : {str (e)}")



#----------------------fichier------------

def connexion_ECDH(objet_a, objet_b):
    print(" Génération des clés ECC...")

    # Génération des clés
    generate_keys(objet_a)
    generate_keys(objet_b)

    pub_a, priv_a = load_ecc_keys(objet_a)
    pub_b, priv_b = load_ecc_keys(objet_b)


        # Échange des clés publiques
    key_a = derive_shared_key(priv_a, pub_b)
    key_b = derive_shared_key(priv_b, pub_a)

    # Validation
    if key_a == key_b:
        print("Connexion sécurisée validée !")
        etat_cnx = "connexion validée"

        # Vérifie si une connexion entre ces objets existe déjà
        connexion_existante = False
        for bloc in blockchain.chain:
            header = bloc["BlockHeader"]
            if ((header["ObjetA"] == objet_a and header["ObjetB"] == objet_b) or
                (header["ObjetA"] == objet_b and header["ObjetB"] == objet_a)):
                connexion_existante = True
                break
        if connexion_existante:
            print(f"Connexion entre {objet_a} et {objet_b} déjà enregistrée.")   
        else:
                blockchain.addBlock(
                    BlockHeight=len(blockchain.chain),
                    prevBlockHash=blockchain.chain[-1]['BlockHeader']['blockHash'],
                    objetA=objet_a,
                    objetB=objet_b)
                save_blockchain_to_json(blockchain)
                print(f"Bloc ajouté entre {objet_a} et {objet_b}")

    else:
        print("Échec de la validation ! ")
        etat_cnx = "échec de connexion"

    return {
        "pub_a": pub_a.export_key(format='PEM'),
        "pub_b": pub_b.export_key(format='PEM'),
        "etat_cnx": etat_cnx,
        }

