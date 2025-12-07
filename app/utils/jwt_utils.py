import jwt
from datetime import datetime, timedelta
from flask import current_app

def create_token(user_id: int, email: str, expires_in_hours: int = 24) -> str:
    """Crée un token JWT"""
    payload = {
        'user_id': user_id,
        'email': email,
        'exp': datetime.utcnow() + timedelta(hours=expires_in_hours),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')

def decode_token(token: str) -> dict:
    """Décode et vérifie un token JWT"""
    try:
        return jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
    except jwt.ExpiredSignatureError:
        return None  # Token expiré
    except jwt.InvalidTokenError:
        return None  # Token invalide

def get_token_from_header(authorization_header: str) -> str:
    """Extrait le token du header Authorization"""
    if not authorization_header:
        return None
    if authorization_header.startswith('Bearer '):
        return authorization_header[7:]
    return None
