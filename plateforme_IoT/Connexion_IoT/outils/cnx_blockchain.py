import json
import os
from outils.Blockchain.blockchain import Blockchain, save_blockchain_to_json

def cnx_valide(a,b,Txs):
    if (Txs == True):
        return "Connexion validée"
    else:
        return "Connexion refusée"

#dans cette fonction on verifie si deux objet sont connecter de maniere direct ou indirect, partant d'un objet demander (Objet A ou objet B) vers l'objet inverse 
#elle utilise un parcours récursif, en évitant les boucles infinies grâce à un ensemble d’objets déjà visités (visites).
def parcourir_liste(liste_couples, objet_chrch, objet_trouv, visites=None):
    if visites is None:
        visites = set()# initialise l'ensemble des objets déjà visités comme ensemble vide, memorise aussi les objets vesités



    #Condition d'arrêt, verifie sur tout la chaine le parcours vers l'objet demander,  on arrive à atteindre l’objet final (objet_trouv) à partir de l’objet de départ (objet_chrch) donc la connexion est validée
    if objet_chrch == objet_trouv or objet_trouv == objet_chrch:# trouver un chemain de IOT_Y vers IOT_F, elle parcours la chaine jusqu'a trouver un chemain ou la objet_touv == a l'objet_chrch
        return True#Si l’objet actuel objet_chrch est égal à l’objet cible objet_trouv, alors on a trouvé un chemin
    visites.add(objet_chrch)#marque objet_chrch comme visité en l’ajoutant à l’ensemble visites, évite de revenir en arrière ou boucler indéfiniment


    # decider si (a & b) ou (b & a) 
    for a, b, txs in liste_couples:
        if txs and ((a == objet_chrch and b not in visites) or (b == objet_chrch and a not in visites)):#  a == source:l'objet qu'on est en train de chercher and  tsx:lien entre a et b est valide and on n’a pas encore visité b
            if a == objet_chrch:
                voisin = b
            else:
                voisin = a #ici on determine l'objet a chercher et a trouver
            if parcourir_liste(liste_couples, voisin, objet_trouv, visites):
                return True
    return False
    

#def afficher_couples_relatifs(liste_couples, A_input, B_input):
#    print(f"\n Couples en lien avec '{A_input}' ou '{B_input}' :")
 #   for a, b, txs in liste_couples:
  #      if a == A_input or b == A_input or a == B_input or b == B_input:
            #statut = cnx_valide(a, b, txs)
   #         print(f"({a}, {b}): {statut}")

def afficher_couples_relatifs(liste_couples, A_input, B_input):
    print(f"\n Couples liés (directs ou indirects) à '{A_input}' ou '{B_input}' :")

    visites = set()
    couples_affiches = set()

    def explorer(objet):
        if objet in visites:
            return
        visites.add(objet)
        for a, b, txs in liste_couples:
            if a == objet or b == objet:
                statut = cnx_valide(a, b, txs)   
                if (a, b) not in couples_affiches and (b, a) not in couples_affiches:
                    print(f"({a}, {b}): {statut}")
                    couples_affiches.add((a, b))
                voisin = b if a == objet else a
                explorer(voisin)

    # On lance la recherche à partir de A_input et B_input
    explorer(A_input)
    explorer(B_input)


def charger_blockchain_depuis_fichier(mon_fichier="blockchain.json"):
    base_dir = os.path.dirname(os.path.abspath(__file__))  # outils/
    # On remonte d'un dossier pour aller dans Connexion_IoT/
    chemin_fichier = os.path.join(base_dir, "..", mon_fichier)
    chemin_fichier = os.path.abspath(chemin_fichier)

    print("DEBUG: Chargement depuis", chemin_fichier)

    with open(chemin_fichier, "r") as f:
        blockchain_data = json.load(f)

    
    if isinstance(blockchain_data, dict) and "chain" in blockchain_data:
        blockchain_data = blockchain_data["chain"]

    liste_couples = []
    for block in blockchain_data:
        if "BlockHeader" in block:
            a = block["BlockHeader"]["ObjetA"]
            b = block["BlockHeader"]["ObjetB"]
            txs = block.get("Txs", False) is True
            liste_couples.append((a, b, txs))
        else:
            print(" Bloc sans Info_block:", block)
    
    return liste_couples


def test_connexion(objetA, objetB):
    """
    Teste si la connexion est possible directement ou indirectement.
    Retourne True si connexion déjà validée, sinon False.
    """
    blockchain = Blockchain()
    liste_couples = charger_blockchain_depuis_fichier()
    afficher_couples_relatifs(liste_couples, objetA, objetB)

    print(" -> Tester la légibilité à la connexion !!")
    # Vérifie si le couple direct existe déjà
    couple_direct_existe = any(
        (a == objetA and b == objetB) or (a == objetB and b == objetA)
        for a, b, txs in liste_couples
    )

    if not couple_direct_existe:
        # Ajouter un nouveau bloc pour cette première connexion directe
        blockchain.addBlock(
            BlockHeight=len(blockchain.chain),
            prevBlockHash=blockchain.chain[-1]['BlockHeader']['blockHash'],
            objetA=objetA,
            objetB=objetB
        )
        save_blockchain_to_json(blockchain)
        #print(f"Bloc ajouté entre {objetA} et {objetB}")
    else:
        print(f"[INFO] Connexion directe déjà existante entre {objetA} et {objetB}")




    if parcourir_liste(liste_couples, objetA, objetB):
        print(f"\n Connexion validée entre {objetA} et {objetB}")
        return True
    else:
        print(f"\n Aucune connexion trouvée entre {objetA} et {objetB}")
        return False


def main():
    """Mode test manuel dans le terminal."""
    A_input = input('Entrez le nom de objet_A à tester  : ').strip()
    B_input = input('Entrez le nom de objet_B à tester  : ').strip()
    test_connexion(A_input, B_input)
    

if __name__ == "__main__":
    main()
