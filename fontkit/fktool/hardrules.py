"""The kit's rules are locked (rule 31): encrypted in rules.lock. They open only with the password."""
import os, json, base64, getpass
from .policy import *                       # the lists the checks use
LOCK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'rules.lock')

def _key(password, lock):
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode(lock['salt']), iterations=lock['iter']).derive(password.encode())

def text(password=None):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    lock = json.load(open(LOCK)); password = password or os.environ.get('FONTKIT_KEY') or getpass.getpass('Password: ')
    try: return AESGCM(_key(password, lock)).decrypt(base64.b64decode(lock['iv']), base64.b64decode(lock['ct']), None).decode()
    except Exception: raise SystemExit('wrong password, or rules.lock was changed')

def seal(new_text, password=None):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    lock = json.load(open(LOCK)); password = password or os.environ.get('FONTKIT_KEY') or getpass.getpass('Password: ')
    text(password)                          # the password must open the current lock first
    salt, iv = os.urandom(16), os.urandom(12); lock.update(salt=base64.b64encode(salt).decode(), iv=base64.b64encode(iv).decode())
    lock['ct'] = base64.b64encode(AESGCM(_key(password, lock)).encrypt(iv, new_text.encode(), None)).decode()
    json.dump(lock, open(LOCK, 'w')); print('rules sealed in rules.lock (copy it into NiteCorp-Fontkit.html too: `fontkit.py app`)')
