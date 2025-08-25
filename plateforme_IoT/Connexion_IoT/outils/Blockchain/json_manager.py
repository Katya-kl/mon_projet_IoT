import json
import os

def save_blockchain_to_json(blockchain, filename='blockchain.json'):
    with open(filename, 'w') as f:
        json.dump(blockchain.to_dict(), f, indent=4)

def load_blockchain_from_json_file(filename='blockchain.json'):
    if os.path.exists(filename):
        with open(filename, "r") as f:
            data = json.load(f)
        from outils.Blockchain.blockchain import Blockchain
        return Blockchain.from_dict(data)
    return None