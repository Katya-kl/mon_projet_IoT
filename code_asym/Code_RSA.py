import rsa

# Étape 1 : Génération des clés
public_key, private_key = rsa.newkeys(1024)#generetion de la clé aleatoire



#  Étape 2 : Sauvegarde des clés
with open("Clé_publique.pem", "wb") as f:#ouvrir un fichier f
    f.write(public_key.save_pkcs1("PEM"))#sauvgarder les clés dans un fichier standarisé en Pkcs#1 

with open("Clé_privée.pem", "wb") as f:
    f.write(private_key.save_pkcs1("PEM"))#"PEM"est un format texte utilisé pour représenter des données binaires (comme des clés publiques/privées) en base64

print(" Clés générées et sauvegardées.")



# Lecture des clés publiques et privées pour un autre objet (Objet B par exemple)
with open("Clé_publique.pem", "rb") as f:
    public_key_B = rsa.PublicKey.load_pkcs1(f.read())


#Partie 3 : Chiffrement et Envoi du Message
#Lorsqu'Objet A veut envoyer un message à Objet B, il chiffre le message avec la clé publique de Objet B
#  Étape 3 : Chiffrement du message
message = "Hello je suis objet A, c’est un message RSA !"
message_bytes = message.encode()  # encodage en bytes, convertir les caractère en format utf-8 par defaut 

# Chiffrement avec la clé publique
encrypted_message = rsa.encrypt(message_bytes, public_key)#on chiffre le message avec la clé publique de B puis l'enregister dans le fichier avec la focntion f.write



with open("encrypted.message", "wb") as f:
    f.write(encrypted_message)#ce qui ma creer le ficher ou il a enregistrer le message chiffrer "encrypted.message"
print(" Message chiffré :", encrypted_message)


#Partie 4 : Réception et Déchiffrement du Message
#Lorsqu'Objet B reçoit un message, il utilise sa clé privée pour le déchiffrer.

#  Étape 4 : Déchiffrement avec la clé privée
#lecture des clés pour un autre objet
with open("encrypted.message", "rb") as f:
    encrypted_from_file = f.read()#lire le fichier 

decrypted_bytes = rsa.decrypt(encrypted_from_file, private_key)#on dechiffre le message avec la clé privée de B 
decrypted_message = decrypted_bytes.decode()#on convertit ces octets (qui sont en binaire) en une chaîne de caractères

print(" Message déchiffré :", decrypted_message)