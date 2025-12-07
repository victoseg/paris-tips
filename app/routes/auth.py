from flask import Blueprint, request, jsonify
from app.models import db, User, PasswordResetToken
from app.utils.password import hash_password, check_password
from app.utils.jwt_utils import create_token
from app.middleware.auth import token_required
import secrets
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    """registration endpoint"""
    data = request.get_json()
    
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')
    
    if not all([email, password, name]):
        return jsonify({'success': False, 'error': 'Email, mot de passe et nom requis'}), 400
    
    #check if email already exists
    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'error': 'Cet email est déjà utilisé'}), 409
    
    #check if name already exists
    if User.query.filter_by(name=name).first():
        return jsonify({'success':False, 'error': 'Ce nom est déjà utilisé'}), 409
    
    #hash password
    hashed_password = hash_password(password)
    
    #create user
    user = User(
        email=email,
        password=hashed_password,
        name=name,
        avatar_url=data.get('avatar_url', '👤'))
    
    db.session.add(user)
    db.session.commit()
    
    #generate token
    token = create_token(user.id, user.email)
    
    return jsonify({
        'success': True,
        'message': 'Compte créé avec succès',
        'token': token,
        'user': user.to_dict()}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """login endpoint"""
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    if not all([email, password]):
        return jsonify({'success': False, 'error': 'Email et mot de passe requis'}), 400
    
    #get user
    user = User.query.filter_by(email=email).first()
    
    if not user or not check_password(password, user.password):
        return jsonify({'success': False, 'error': 'Email ou mot de passe incorrect'}), 401
    
    #generate token
    token = create_token(user.id, user.email)
    return jsonify({
        'success': True,
        'message': 'Connexion réussie',
        'token': token,
        'user': user.to_dict()}), 200

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_profile(current_user):
    """get current user profile"""
    user = User.query.get(current_user['user_id'])
    if not user:
        return jsonify({'success': False, 'error': 'Utilisateur non trouvé'}), 404
    return jsonify({
        'success': True,
        'data': user.to_dict()}), 200
    

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """send password reset email"""
    data = request.get_json()
    email = data.get('email')
    
    if not email:
        return jsonify({'success': False, 'error': 'Email requis'}), 400
    
    #check if user exists
    user = User.query.filter_by(email=email).first()
    
    if not user:
        #for security don't reveal if email exists
        return jsonify({
            'success': True, 
            'message': 'Si cet email existe, un lien de réinitialisation a été envoyé'}), 200
    
    #generate reset token
    reset_token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=1)  # Expire dans 1 heure
    
    #delete old token if exists
    old_token = PasswordResetToken.query.filter_by(user_id=user.id).first()
    if old_token:
        db.session.delete(old_token)
    
    #create new token
    new_token = PasswordResetToken(
        user_id=user.id,
        token=reset_token,
        expires_at=expires_at)
    db.session.add(new_token)
    db.session.commit()
    
    #send email
    try:
        send_reset_email(email, user.name, reset_token)
    except Exception as e:
        print(f"Erreur envoi email: {e}")
        return jsonify({
            'success': False, 
            'error': 'Erreur lors de l\'envoi de l\'email'}), 500
    
    return jsonify({
        'success': True,
        'message': 'Un email de réinitialisation a été envoyé'}), 200


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """reset password with valid token"""
    data = request.get_json()
    token = data.get('token')
    new_password = data.get('password')
    
    if not token or not new_password:
        return jsonify({'success': False, 'error': 'Token et mot de passe requis'}), 400
    
    if len(new_password) < 8:
        return jsonify({'success': False, 'error': 'Le mot de passe doit contenir au moins 8 caractères'}), 400
    
    #verify token with ORM
    reset_token = PasswordResetToken.query.filter_by(token=token).first()
    if not reset_token:
        return jsonify({'success': False, 'error': 'Token invalide'}), 400
    
    #check if token has expired
    if datetime.utcnow() > reset_token.expires_at:
        return jsonify({'success': False, 'error': 'Token expiré'}), 400
    
    #update password
    user = User.query.get(reset_token.user_id)
    if not user:
        return jsonify({'success': False, 'error': 'Utilisateur non trouvé'}), 404
    user.password = hash_password(new_password)
    
    #delete used token
    db.session.delete(reset_token)
    db.session.commit()
    return jsonify({
        'success': True,
        'message': 'Mot de passe réinitialisé avec succès'}), 200

def send_reset_email(to_email, user_name, reset_token):
    """send password reset email"""
    
    #smtp configuration
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', 587))
    smtp_user = os.getenv('SMTP_USER', 'votre-email@gmail.com')
    smtp_password = os.getenv('SMTP_PASSWORD', 'votre-mot-de-passe')
    
    #reset url
    reset_url = f"http://localhost:5000/reset-password?token={reset_token}"
    
    #create message
    msg = MIMEMultipart('alternative')
    msg['Subject'] = 'Paris Tips - Réinitialisation de mot de passe'
    msg['From'] = smtp_user
    msg['To'] = to_email
    
    #html content
    html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; padding: 20px;">
        <div style="max-width: 600px; margin: 0 auto; background: #f9f9f9; padding: 30px; border-radius: 10px;">
          <h2 style="color: #5A3A5E;">🗺️ Paris Tips</h2>
          <h3>Bonjour {user_name},</h3>
          <p>Vous avez demandé à réinitialiser votre mot de passe.</p>
          <p>Cliquez sur le bouton ci-dessous pour créer un nouveau mot de passe :</p>
          <div style="text-align: center; margin: 30px 0;">
            <a href="{reset_url}" 
               style="background: linear-gradient(135deg, #5A3A5E 0%, #4A2D4E 100%);
                      color: white;
                      padding: 15px 30px;
                      text-decoration: none;
                      border-radius: 10px;
                      font-weight: bold;
                      display: inline-block;">
              Réinitialiser mon mot de passe
            </a>
          </div>
          <p style="color: #666; font-size: 14px;">
            Ce lien expire dans 1 heure.
          </p>
          <p style="color: #666; font-size: 14px;">
            Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.
          </p>
          <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
          <p style="color: #999; font-size: 12px; text-align: center;">
            Paris Tips - Votre carnet d'adresses parisiennes
          </p>
        </div>
      </body>
    </html>
    """
    
    #plain text content (fallback)
    text = f"""
    Bonjour {user_name},
    
    Vous avez demandé à réinitialiser votre mot de passe pour Paris Tips.
    
    Cliquez sur ce lien pour créer un nouveau mot de passe :
    {reset_url}
    
    Ce lien expire dans 1 heure.
    
    Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.
    
    Paris Tips - Votre carnet d'adresses parisiennes
    """
    
    part1 = MIMEText(text, 'plain')
    part2 = MIMEText(html, 'html')
    msg.attach(part1)
    msg.attach(part2)
    
    #send email
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(msg)