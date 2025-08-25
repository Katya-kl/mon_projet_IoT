import json

def save_blockchain_to_json(blockchain, filename='blockchain.json'):
    json_chain = []
    for block in blockchain.chain:
        block_dict = {
            'num': block['num'],  # si c'est un dict (.__dict__)
            'Info_block': block['BlockHeader'],
            'Txs': block['Txs']
        }
        json_chain.append(block_dict)

    with open(filename, 'w') as f:
        json.dump(json_chain, f, indent=4)

def load_blockchain_from_json(filename='blockchain.json'):
    with open(filename, 'r') as f:
        data = json.load(f)
    return data


def load_blockchain_from_json_file(filename='blockchain.json'):
    data = load_blockchain_from_json(filename)
    blockchain = Blockchain()

    for block_info in data:
        block_header_info = block_info['Info_block']
        block_header = BlockHeader(
            timestamp=block_header_info['timestamp'],
            ObjetA=block_header_info['ObjetA'],
            ObjetB=block_header_info['ObjetB'],
            pub_keyA=block_header_info['pub_keyA'],
            pub_keyB=block_header_info['pub_keyB'],
            prevBlockHash=block_header_info['prevBlockHash'],
            blockHash=block_header_info['blockHash']
        )
        block = Block(
            num=block_info['num'],
            BlockHeader=block_header.__dict__,
            Txs=block_info['Txs']
        )

        
        blockchain.chain.append(block.__dict__)

    return blockchain