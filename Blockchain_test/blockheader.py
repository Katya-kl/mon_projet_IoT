from Blockchain.util import hash256

class BlockHeader : 
	def __init__(self,  ObjetA, ObjetB, pub_keyA, pub_keyB, timestamp, prevBlockHash):
		self.timestamp = timestamp
		self.ObjetA = ObjetA
		self.ObjetB = ObjetB
		self.pub_keyA = pub_keyA 
		self.pub_keyB = pub_keyB
		self.prevBlockHash = prevBlockHash
		self.blockHash= self.calculate_hash()
		#self.fullTime = datetime.datetime.now()

	def calculate_hash(self):
		return hash256((self.prevBlockHash + 
						self.ObjetB + 
						self.ObjetA +
						self.pub_keyA +
						self.pub_keyB +
					str(self.timestamp)).encode()).hex()#reenvouye le resultat dans le format d'octet puis le convertir en hexadécimal
			#self.nonce += 1
			#affichage du Nb de hachages qui sont générés avant de trouver le nonce du '0000'
			#print(f"Mineur debute {self.nonce}", end = '\r')
	