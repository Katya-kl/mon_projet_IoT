from Objet import generate_and_save_keys  
from Crypto.PublicKey import ECC
import os


import time
import sys 
sys.path.append('/Users/katia.kloul/mon_projet/Blockchain')


from Blockchain.block import Block 
from Blockchain.blockheader import BlockHeader
from Blockchain.util import hash256
from .json_manager import save_blockchain_to_json, load_blockchain_from_json_file
import json


ZERO_HASH = '0' * 64
#VERSION = 1# définit que tous les blocs actuels utilisent V1, si on modifie la structure (par exemple ajouter une signature ou un identifiant d'objet connecté), passage à V2.

class Blockchain:
	def __init__(self):
		self.chain = []#liste vide qui contiendra tous les blocs.
		self.GenesisBlock()#créer le tout premier bloc

	def GenesisBlock(self):
		BlockHeight = 0#hauteur 0(num du block), 
		prevBlockHash = ZERO_HASH# defini sous 64 *"0", hash precedant nul
		self.addBlock(BlockHeight, prevBlockHash)#ajouté avec la méthode addBlock

	def addBlock(self, BlockHeight, prevBlockHash):#la methode d'ajout de block qui prend en entrer le block précédent
		#  Simuler des données pour le bloc (à remplacer plus tard par des vraies entrées)
		objetA = input("🔹 Entrez le nom de l'objet A : ").strip()
		objetB = input("🔹 Entrez le nom de l'objet B : ").strip()

		# Générer et sauvegarder les clés si elles n'existent pas
		generate_and_save_keys(objetA)
		generate_and_save_keys(objetB)

		folder = "cles_objets"
		pub_keyA_path = os.path.join(folder, f"{objetA.strip().replace(' ', '_').lower()}_pubkey.pem")
		pub_keyB_path = os.path.join(folder, f"{objetB.strip().replace(' ', '_').lower()}_pubkey.pem")

		with open(pub_keyA_path, 'rt') as f:
			pub_keyA = f.read()
		with open(pub_keyB_path, 'rt') as f:
			pub_keyB = f.read()


		timestamp = time.time()#.now()#.strftime("%I:%M %p  %m/%d/%Y").lstrip("0")#Horodatage actuel du bloc/ .lstrip("0") sert à supprimer le zéro au début de la chaîne, uniquement s'il est en première position.
		Transaction = True 
		#merkleRoot = hash256(Transaction.encode()).hex()#Hash du contenu de la transaction, C’est une preuve d’intégrité des transactions du bloc actuel.
		
		block_header = BlockHeader( objetA, objetB, pub_keyA, pub_keyB, timestamp, prevBlockHash)#Crée un en-tête de bloc avec les données précédentes.
		#block = Block(num=BlockHeight, BlockHeader=block_header, Txs=Transaction)
		self.chain.append(Block(num= BlockHeight, BlockHeader= block_header.__dict__, Txs= Transaction).__dict__)#Crée un objet Block avec les données, et l’ajoute à la chaîne sous forme de dictionnaire (.__dict__).
		#ici on montrera l'objet eu lieu de monter les valeurs dans ce format d'outil (avant le mettre en caractère)
		#print(json.dumps(self.chain, indent= 4, ensure_ascii=False))#convertir la blockchain en texte lisible au format JSON, puis l'affiche avec print(). puis on ajoute le dictionnaire (__dict__) de l’objet Block
												#ensure_ascii=False :  Cela affichera bien tous les caractères accentués (comme à, é, ç, etc.) dans un format lisible et naturel.

	#def test_connexion(self):

													

	def main(self):
	    for i in range(2):  # Ajoute 10 blocs après le Genesis block
	        lastBlock = self.chain[-1]  # Prend directement le dernier bloc
	        BlockHeight = lastBlock["num"] + 1
	        prevBlockHash = lastBlock['BlockHeader']['blockHash']
	        self.addBlock(BlockHeight, prevBlockHash)

	    # Affiche une seule fois toute la blockchain à la fin
	    print(json.dumps(self.chain, indent=4, ensure_ascii=False))
	    # Sauvegarde dans le fichier
	    save_blockchain_to_json(self)


if __name__ == "__main__":
	print("Création de la blockchain...")
	blockchain = Blockchain()
	blockchain.main()
