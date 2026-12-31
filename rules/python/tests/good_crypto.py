import hashlib
import secrets
import uuid

from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from hashids import Hashids

aead = AESGCM(AESGCM.generate_key(bit_length=256))
k1 = rsa.generate_private_key(public_exponent=65537, key_size=3072)
request_id = uuid.uuid4()
reset_token = secrets.token_urlsafe(32)
h = Hashids(salt=HASHIDS_SALT, min_length=8)
digest = hashlib.sha256(file_bytes).hexdigest()
