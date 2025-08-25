from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from hashlib import md5 #garentit que notre clé est de taille 16oct n'importe quel clé que nous entrons (on utilise fct de hachage)
from secrets import token_bytes




def encrypt(file_path):

	# 1. Générer la clé
	key = token_bytes(16)
		# 2. Enregistrer la clé dans un fichier .key
	with open("ma_cle.key", "wb") as key_file:
		key_file.write(key)
		#obtention du hachage de la clé qui est de 16 oct
		#key_hash = md5(key.encode('ascii')).digest() #obtenir une clé de les réels 16octs de hachage // c'est une clé fixe (si quelqu'un conner le mdp il peut retrouver la clé)
	print("Clé AES:", key)
	#obtenir de cette clé 
	cipher = AES.new(key, AES.MODE_EAX)
	nonce = cipher.nonce 
	# Lire le fichier et chiffrer son contenu
	with open(file_path, 'rb') as input_file:  # Ouvrir le fichier en mode binaire 
		file_bytes = input_file.read()  # Lire les données du fichier
    

 	#Encrypt
	ciphertext, tag = cipher.encrypt_and_digest(file_bytes)
	with open(file_path, 'wb') as output_file:
		output_file.write(cipher.nonce + tag + ciphertext)
		print(" Fichier chiffré avec succès.")


def decrypt(file_path):

	#Decrypt / choix 2
	#lit la clé de sauvgarde
	with open("ma_cle.key", "rb") as key_file:
		key=key_file.read()
		print("Clé AES:", key)

   #ici on va remplacer le fichier avec le  cryptage ou decryptage
	with open(file_path,'rb') as input_file:
		data= input_file.read()

		#extraire nonce, tag, données
		nonce = data[:16]
		tag = data[16:32]
		ciphertext = data[32:]

		cipher = AES.new(key, AES.MODE_EAX, nonce= nonce)
		try:

			plaintext= cipher.decrypt_and_verify(ciphertext, tag)
			# Remplace le fichier original avec le contenu déchiffré
			with open(file_path, 'wb') as output_file:
				output_file.write(plaintext)
		except ValueError:
			print("Échec de la vérification du MAC, le fichier peut avoir été modifié ou corrompu.")



while True:  # Le code s'exécute en boucle
    print('Choose one of the following operations:\n \t1- Encrypt\n\t2- Decrypt')
    operation = input('Your choice')
    
    if operation not in ['1', '2']:
        break
    
    file_path = input('File path:')  # Demande le chemin du fichier
    
    if operation == '1':
        encrypt(file_path)  # Chiffre le fichier
    else:
        decrypt(file_path)  # Déchiffre le fichier



     


        	
        	





		
	 	