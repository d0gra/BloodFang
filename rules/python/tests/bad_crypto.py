import hashlib
import random
import uuid

from Crypto.Cipher import AES, DES
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from hashids import Hashids
from django.conf import settings

# expect: py.crypto.weak-cipher
c1 = DES.new(key, DES.MODE_CBC, iv)
# expect: py.crypto.weak-cipher
c2 = Cipher(algorithms.ARC4(key), mode=None)
# expect: py.crypto.ecb-mode
c3 = Cipher(algorithms.AES(key), modes.ECB())
# expect: py.crypto.ecb-mode
c4 = AES.new(key, AES.MODE_ECB)
# expect: py.crypto.unauthenticated-mode
c5 = AES.new(key, AES.MODE_CBC, iv)
# expect: py.crypto.weak-key-size
k1 = rsa.generate_private_key(public_exponent=65537, key_size=1024)
# expect: py.crypto.empty-key
c6 = AES.new("", AES.MODE_GCM)
# expect: py.crypto.uuid1
request_id = uuid.uuid1()
# expect: py.crypto.insecure-random
reset_token = random.randint(100000, 999999)
# expect: py.crypto.hardcoded-hmac-or-hashids-salt
h = Hashids(salt=settings.SECRET_KEY, min_length=8)
# expect: py.crypto.md5-password
stored = hashlib.md5(password.encode()).hexdigest()
