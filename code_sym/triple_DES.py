from Crypto.Cipher import DES3
from Crypto.Random import get_random_bytes

while True:
   try:
      cle = DES3.adjust_key_parity(get_random_bytes(24))
      break 
   except ValueError:
      pass 

def encrypt(msg):
   cipher = DES3.new(cle, DES3.MODE_EAX)
   nonce = cipher.nonce
   ciphertext = cipher.encrypt(msg.encode('utf-8'))
   return nonce, ciphertext

def decrypt(nonce, ciphertext):
   cipher = DES3.new(cle, DES3.MODE_EAX, nonce=nonce)  
   plaintext = cipher.decrypt(ciphertext)
   return plaintext.decode('utf-8')

nonce, ciphertext = encrypt(input('entrer le message: '))
plaintext = decrypt(nonce, ciphertext)

print(f'cipher text:{ciphertext}')
print(f'plain text:{plaintext}')
#ici les nonce sont generé aleatroirement, ce qui veut dire qu'apres le chiffrement le fichier nous devons egalemnt garder une trace des nonce