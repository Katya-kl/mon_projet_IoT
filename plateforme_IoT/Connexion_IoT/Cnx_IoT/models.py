import sys
from django.db import models
from outils.crypto import generate_keys
from outils.crypto import connexion_ECDH
from outils.crypto import load_ecc_keys, derive_shared_key, encrypt, decrypt
#from django.contrib.auth.models import User
from api_rest.models import User  
from outils.cnx_blockchain import test_connexion
import uuid
import os

#BASE_DIR = os.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
#sys.path.append(BASE_DIR)
class Connexion(models.Model):
    objet_a = models.CharField(max_length=256)
    objet_b = models.CharField(max_length=256)
    timestamp = models.DateTimeField(auto_now_add=True)
    cle_publique_a = models.TextField()#Stocke les clés publiques des deux objets, en texte PEM.
    cle_publique_b = models.TextField()
    etat_cnx = models.CharField(max_length=100, default="connexion non validée")
    fichier = models.FileField(upload_to='fichiers/', null=True, blank=True)
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="connexions", null=True)


    def _assure_local_keys(self, objet_name):
        """
        S'assure que les clés ECC locales existent pour l'objet (ne régénère que si absent).
        Important : on évite de régénérer pour rester cohérent avec la clé publique
        déjà publiée dans la blockchain.
        """
        try:
            pub, priv = load_ecc_keys(objet_name)
            return pub, priv
        except Exception:
            # clés absentes → on les crée une seule fois
            generate_keys(objet_name)
            pub, priv = load_ecc_keys(objet_name)
            return pub, priv


    def save(self, *args, **kwargs):
        # On supprime espaces inutiles
        self.objet_a = self.objet_a.strip()
        self.objet_b = self.objet_b.strip()

        # 1. Vérification dans la blockchain AVANT ECDH
        if test_connexion(self.objet_a, self.objet_b):
            print(f"[INFO] Connexion déjà validée entre {self.objet_a} et {self.objet_b} (via blockchain)")
            self.etat_cnx = "connexion validée d'après la (blockchain)"

            # S'assurer que les clés existent
            pub_a, priv_a = self._assure_local_keys(self.objet_a)
            pub_b, priv_b = self._assure_local_keys(self.objet_b)

            # Stocker les PEM dans la base
            self.cle_publique_a = pub_a.export_key(format="PEM") if hasattr(pub_a, "export_key") else str(pub_a)
            self.cle_publique_b = pub_b.export_key(format="PEM") if hasattr(pub_b, "export_key") else str(pub_b)

            super().save(*args, **kwargs)


            if self.etat_cnx.startswith("connexion validée") and self.fichier:
                try:
                    # On dérive la clé partagée à la volée via priv_a + pub_b (fait dans encrypt()).
                    chemin = self.fichier.path

                    # Chiffrement à destination de B avec priv_a + pub_b
                    encrypt(
                        chemin,
                        public_key=pub_b,
                        private_key=priv_a,
                        sender_name=self.objet_a,
                        receiver_name=self.objet_b,
                    )
                    print("[INFO] Fichier chiffré avec succès.")

                    # Déchiffrement immédiat (uniquement test)
                    decrypt(
                        chemin,
                        public_key=pub_b,
                        private_key=priv_a,
                        sender_name=self.objet_a,
                        receiver_name=self.objet_b,
                    )
                    print("[INFO] Fichier déchiffré avec succès (test).")


                except Exception as e:
                    print(f"[ERREUR] Chiffrement/Déchiffrement : {e}")

        else:
            # Aucun chemin (direct/indirect) en blockchain 
            print(f"[INFO] Aucune connexion (même indirecte) trouvée entre {self.objet_a} et {self.objet_b}.")
            self.etat_cnx = "connexion non validée"
            # On sauve l'état et on sort sans chiffrer
            super().save(*args, **kwargs)
            











        #else:
         #   print(f"[INFO] Aucune connexion trouvée, lancement de ECDH entre {self.objet_a} et {self.objet_b}")
          #  generate_keys(self.objet_a)
           # generate_keys(self.objet_a)
            #generate_keys(self.objet_b)
            #result = connexion_ECDH(self.objet_a, self.objet_b)
            #self.cle_publique_a = result["pub_a"]
            #self.cle_publique_b = result["pub_b"]
            #self.etat_cnx = result["etat_cnx"]
            #pub_a, priv_a = load_ecc_keys(self.objet_a)
            #pub_b, priv_b = load_ecc_keys(self.objet_b)

        # Sauvegarde en base
        #super().save(*args, **kwargs)

        # 2. Chiffrement si connexion validée et fichier fourni
        #if self.etat_cnx.startswith("connexion validée") and self.fichier:
        #    try:
         #       chemin = self.fichier.path
          #      encrypt(chemin, public_key=pub_b, private_key=priv_a,
           #             sender_name=self.objet_a, receiver_name=self.objet_b)
           #     decrypt(chemin, public_key=pub_b, private_key=priv_a,
           #             sender_name=self.objet_a, receiver_name=self.objet_b)
           # except Exception:
           #     print(f"Erreur chiffrement/déchiffrement") 