import hashlib
import os
import base64
import hmac

def hash_password(password: str, iterations: int = 600_000) -> str:
    """Hashe un mot de passe avec PBKDF2-HMAC-SHA256"""
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, iterations)
    salt_b64 = base64.b64encode(salt).decode('utf-8')
    hash_b64 = base64.b64encode(dk).decode('utf-8')
    return f"pbkdf2_sha256${iterations}${salt_b64}${hash_b64}"

def check_password(password: str, stored_hash: str) -> bool:
    """Vérifie un mot de passe contre son hash"""
    try:
        algorithm, iterations, salt_b64, hash_b64 = stored_hash.split('$')
    except Exception:
        return False
    
    iterations = int(iterations)
    salt = base64.b64decode(salt_b64)
    stored_dk = base64.b64decode(hash_b64)
    new_dk = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, iterations)
    return hmac.compare_digest(stored_dk, new_dk)