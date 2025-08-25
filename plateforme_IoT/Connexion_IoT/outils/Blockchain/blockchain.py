from .Objet import generate_and_save_keys
from Crypto.PublicKey import ECC
import os
import time
import sys
sys.path.append('/Users/katia.kloul/mon_projet/Blockchain')

from .block import Block
from .blockheader import BlockHeader
from .util import hash256
from .json_manager import save_blockchain_to_json, load_blockchain_from_json_file
import json

ZERO_HASH = '0' * 64


class Blockchain:
    def __init__(self):
        loaded = load_blockchain_from_json_file()
        if loaded:
            self.chain = loaded.chain
            print(" Blockchain chargée depuis le fichier JSON.")
        else:
            print(" Aucun fichier trouvé. Création d'une nouvelle blockchain.")
            self.chain = []
            self.GenesisBlock()
            save_blockchain_to_json(self)

    def GenesisBlock(self):
        BlockHeight = 0
        prevBlockHash = ZERO_HASH
        timestamp = time.time()
        objetA = "Genesis"
        objetB = "Genesis"
        pub_keyA = "None"
        pub_keyB = "None"

        block_header = BlockHeader(objetA, objetB, pub_keyA, pub_keyB, timestamp, prevBlockHash)
        Transaction = "Bloc Genesis"
        genesis_block = Block(num=BlockHeight, BlockHeader=block_header.__dict__, Txs=Transaction)
        self.chain.append(genesis_block.__dict__)

    def addBlock(self, BlockHeight, prevBlockHash, objetA, objetB):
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

        timestamp = time.time()
        Transaction = True

        block_header = BlockHeader(objetA, objetB, pub_keyA, pub_keyB, timestamp, prevBlockHash)
        self.chain.append(Block(num=BlockHeight, BlockHeader=block_header.__dict__, Txs=Transaction).__dict__)

    def main(self):
        print(json.dumps(self.chain, indent=4, ensure_ascii=False))
        save_blockchain_to_json(self)

    def to_dict(self):
        return {
            "chain": self.chain
        }

    @classmethod
    def from_dict(cls, data):
        blockchain = cls.__new__(cls)  # crée une instance sans appeler __init__

        if isinstance(data, list):
            blockchain.chain = data
        elif isinstance(data, dict):
            blockchain.chain = data.get("chain", [])
        else:
            blockchain.chain = []

        if not blockchain.chain:
            blockchain.GenesisBlock()

        return blockchain


if __name__ == "__main__":
    print("Création de la blockchain...")
    blockchain = Blockchain()
    blockchain.main()
