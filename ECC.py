from Crypto.PublicKey import ECC

# Générer une clé privée basée sur la courbe P-256 ,très utilisée et sécurisée)
private_key = ECC.generate(curve='P-256')

# Exporter les clés au format PEM
private_pem = private_key.export_key(format='PEM')
public_pem = private_key.public_key().export_key(format='PEM')#Convertit la clé publique en texte PEM (lisible et standardisé), un format texte très utilisé pour stocker des clés cryptographiques

# Sauvegarder la clé privée
with open('ECC_privkey.pem', 'wt') as f:
    f.write(private_pem)

# Sauvegarder la clé publique
with open('ECC_pubkey.pem', 'wt') as f:
    f.write(public_pem)

# Fonction pour charger les clés ECC depuis les fichiers
def load_keys():
    with open('ECC_pubkey.pem', 'rt') as f:
        pubkey = ECC.import_key(f.read())

    with open('ECC_privkey.pem', 'rt') as f:
        privkey = ECC.import_key(f.read())

    print(f"\nClé publique (PEM) :\n{pubkey.export_key(format='PEM')}")
    print(f"\nClé privée (PEM) :\n{privkey.export_key(format='PEM')}")

    return pubkey, privkey

# Appel de la fonction pour test
load_keys()