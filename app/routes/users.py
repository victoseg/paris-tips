from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from app.models import db, User
import os

users_bp = Blueprint('users', __name__, url_prefix='/api/users')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    """check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@users_bp.route('', methods=['GET'])
def get_users():
    """get all users"""
    users = User.query.all()
    return jsonify({
        'success': True,
        'data': [user.to_dict() for user in users]
    }), 200


@users_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """get user details"""
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'error': 'Utilisateur non trouvé'}), 404
    
    return jsonify({'success': True, 'data': user.to_dict()}), 200


@users_bp.route('', methods=['POST'])
def create_user():
    """create user"""
    data = request.form
    name = data.get('name')
    
    if not name:
        return jsonify({'success': False, 'error': 'Le nom est requis'}), 400
    
    # check if name already exists
    if User.query.filter_by(name=name).first():
        return jsonify({'success': False, 'error': 'Ce nom est déjà utilisé'}), 409
    
    # handle avatar upload
    avatar_url = None
    if 'avatar' in request.files:
        file = request.files['avatar']
        if file and allowed_file(file.filename):
            filename = secure_filename(f"{name}_{file.filename}")
            filepath = os.path.join('uploads/avatars', filename)
            file.save(filepath)
            avatar_url = f"/uploads/avatars/{filename}"
    
    user = User(name=name, avatar_url=avatar_url)
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Utilisateur créé',
        'data': user.to_dict()
    }), 201