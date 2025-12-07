from functools import wraps
from flask import request, jsonify
from app.utils.jwt_utils import decode_token, get_token_from_header

def token_required(f):
    """Vérifie qu'un token JWT valide est présent"""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        token = get_token_from_header(auth_header)
        
        if not token:
            return jsonify({'success': False, 'error': 'Token manquant'}), 401
        
        payload = decode_token(token)
        if not payload:
            return jsonify({'success': False, 'error': 'Token invalide ou expiré'}), 401
        
        # Passer les infos user à la fonction
        return f(current_user=payload, *args, **kwargs)
    return decorated