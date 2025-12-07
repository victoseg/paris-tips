from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True)
    password = db.Column(db.String(255))
    avatar_url = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    #relations
    places = db.relationship('Place', backref='creator', cascade='all, delete-orphan')
    reset_tokens = db.relationship('PasswordResetToken', backref='user', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'avatar_url': self.avatar_url,
            'created_at': self.created_at.isoformat(),
            'places_count': len(self.places)
        }


class Place(db.Model):
    __tablename__ = 'places'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    address = db.Column(db.Text, nullable=False)
    latitude = db.Column(db.Numeric(10, 8), nullable=False)
    longitude = db.Column(db.Numeric(11, 8), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # bar, restaurant, club, cafe, culturel, autre
    rating = db.Column(db.Integer, default=5)
    comment = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    #CHECK pour Paris
    __table_args__ = (
        db.CheckConstraint('latitude >= 48.8 AND latitude <= 48.9', name='check_paris_lat'),
        db.CheckConstraint('longitude >= 2.2 AND longitude <= 2.5', name='check_paris_lng'),
        db.CheckConstraint('rating >= 1 AND rating <= 5', name='check_rating'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'latitude': float(self.latitude),
            'longitude': float(self.longitude),
            'type': self.type,
            'rating': self.rating,
            'comment': self.comment,
            'created_by': self.created_by,
            'creator_name': self.creator.name,
            'creator_avatar': self.creator.avatar_url,
            'created_at': self.created_at.isoformat()
        }


class PasswordResetToken(db.Model):
    __tablename__ = 'password_reset_tokens'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    token = db.Column(db.String(100), nullable=False, unique=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'token': self.token,
            'expires_at': self.expires_at.isoformat(),
            'created_at': self.created_at.isoformat()
        }