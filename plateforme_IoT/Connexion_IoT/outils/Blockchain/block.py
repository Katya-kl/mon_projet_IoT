class Block:
	"""Block est un conteneur de stockage
	""" 
	def __init__(self, num, BlockHeader, Txs):
		self.num = num#la hauteur du block
		self.BlockHeader = BlockHeader# l'entet du block
		self.Txs = Txs#transactions elle meme (validation de la transaction)
