import json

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
    

def afficher_couples_relatifs(liste_couples, A_input, B_input):
    print(f"\n Couples en lien avec '{A_input}' ou '{B_input}' :")
    for a, b, txs in liste_couples:
        if a == A_input or b == A_input or a == B_input or b == B_input:
            statut = cnx_valide(a, b, txs)
            print(f"({a}, {b}): {statut}")

def charger_blockchain_depuis_fichier(mon_fichier):
    with open(mon_fichier, "r") as f:
        blockchain = json.load(f)

    liste_couples = []
    for block in blockchain:
        a = block["Info_block"]["ObjetA"]
        b = block["Info_block"]["ObjetB"]
        txs = block["Txs"] is True # vérifie si la valeur associée à la clé "Txs" dans le dictionnaire block est exactement True (le booléen, pas une chaîne de caractères).
        liste_couples.append((a, b, txs))
    
    return liste_couples

def main():
    liste_couples = charger_blockchain_depuis_fichier("blockchain.json")

   # liste_couples = [('IOT_A', 'IOT_H', True), 
    #                ('IOT_I', 'IOT_J', True), 
    #                ('IOT_I', 'IOT_K', True), 
    #               ('IOT_H', 'IOT_P', True), 
    #                ('IOT_O', 'IOT_M', True), 
    #                ('IOT_H', 'IOT_U', True), 
    #                ('IOT_U', 'IOT_O', True), 
    #                ('IOT_H', 'IOT_V', True)]

    A_input= input('Entrez le nom de objet_A a tester  : ').strip()
    B_input= input('Entrez le nom de objet_B a tester  : ').strip()

    # 1. Afficher les couples où A ou B apparaissent
    afficher_couples_relatifs(liste_couples, A_input, B_input)
    

    print(" -> tester la legibilité a la connexion !! ")

    if parcourir_liste(liste_couples, A_input, B_input):
        print(f"\n Connexion VALIDE entre {A_input} et {B_input}")
    else:
        print(f"\n Aucune connexion trouvee entre {A_input} et {B_input}")

if __name__ == "__main__":
    main()





    
    #if index >= len(liste_couples):
     #   return # Cas de base : fin de la liste
      #  a, b, txs = liste_couples[index]
      #  print(f"Couple {index + 1} : ({A_input}, {b}, {Txs})")

    #if index >= len(liste_couples):
     #   return # Cas de base : fin de la liste
     #   a, b, txs = liste_couples[index]
      #  print(f"Couple {index + 1} : ({B_input}, {b}, {Txs})") 

    #if ({A_input}, {b}, {Txs}) and ({B_input}, {b}, {Txs}):
     #   {A_input}, {B_input}, {Txs}
      #  print("connexion autorisée")

    #parcourir_liste(liste_couples, index + 1)  # Appel récursif




#parcourir_couples(liste_couples, cnx_valide)
