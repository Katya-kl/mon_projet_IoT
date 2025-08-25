from Crypto.Cipher import DES3
from Crypto.Random import get_random_bytes
from hashlib import md5 #garentit que notre clé est de taille 16oct n'importe quel clé que nous entrons (on utilise fct de hachage)

while True: #le code s'execute en boucle de while 
	print('Choose one of the following operations:\n \t1- Encrypt\n\t2- Decrypt')
	operation = input ('Your choice')
	if operation not in ['1', '2']:
		break 
	file_path = input('File path:')
	key = input('TDES key:')

	#obtention du hachage de la clé qui est de 16 oct
	key_hash = md5(key.encode('ascii')).digest() #obtenir une clé de les réels 16octs de hachage 
	print("Clé DES:", key_hash)# c'est a nous d'écrire la clé (mdp)
 
	#obtenir le triple de cette clé 
	tdes_key = DES3.adjust_key_parity(key_hash)
	cipher = DES3.new(tdes_key, DES3.MODE_EAX, nonce=b'0') 
	 #cipher=chiffrement 
	 # le nonce = b'0' : dans ce cas les nonces, nous voulons enter seulement une clé donc on aura pas besoin des nonces, 
	 #on doit forcer les nonce a etre des octets specifiques

	 #ouverture du fichier dont nous lisons le chemain 
	 # rb: read bytes
	with open(file_path, 'rb') as input_file: 
	 	file_bytes = input_file.read()

	 	if operation == '1':
	 		#Encrypt
	 		new_file_bytes= cipher.encrypt(file_bytes)
	 	else:
	 		#Decrypt 
	 		new_file_bytes= cipher.decrypt(file_bytes)
       #ici on va remplacer le fichier avec le  cryptage ou decryptage
	with open(file_path,'wb') as output_file:
	 	output_file.write(new_file_bytes)
