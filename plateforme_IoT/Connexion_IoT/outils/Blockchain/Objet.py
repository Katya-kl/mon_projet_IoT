from Crypto.PublicKey import ECC
import os




def generate_and_save_keys(objet):
    # Nettoyer le nom
    safe_name = objet.strip().replace(" ", "_").lower()

    # Générer une clé privée basée sur la courbe P-256 ,très utilisée et sécurisée
    private_key = ECC.generate(curve='P-256')
    public_key = private_key.public_key()

    # Exporter les clés au format PEM
    private_pem = private_key.export_key(format='PEM')
    public_pem = public_key.export_key(format='PEM')#Convertit la clé publique en texte PEM (lisible et standardisé), un format texte très utilisé pour stocker des clés cryptographiques


    # Dossier de sortie
    folder = "cles_objets"
    os.makedirs(folder, exist_ok=True)

    # Chemins uniques par objet
    privKeyObjet = os.path.join(folder, f"{safe_name}_privkey.pem")
    pubkeyObjet = os.path.join(folder, f"{safe_name}_pubkey.pem")

    # Sauvegarder la clé privée
    with open(privKeyObjet, 'wt') as f:
        f.write(private_pem)

    # Sauvegarder la clé publique
    with open(pubkeyObjet, 'wt') as f:
        f.write(public_pem)