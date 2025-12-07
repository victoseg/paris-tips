from flask import Blueprint, request, jsonify
from app.models import db, Place, User
from app.middleware.auth import token_required
from sqlalchemy import func

places_bp = Blueprint('places', __name__, url_prefix='/api/places')

@places_bp.route('', methods=['GET'])
def get_places():
    """get all places with optional filters"""
    #filters
    place_type = request.args.get('type')
    min_rating = request.args.get('min_rating', type=int)
    user_id = request.args.get('user_id', type=int)
    search = request.args.get('search')
    
    query = Place.query
    
    if place_type:
        query = query.filter(Place.type == place_type)
    if min_rating:
        query = query.filter(Place.rating >= min_rating)
    if user_id:
        query = query.filter(Place.created_by == user_id)
    if search:
        query = query.filter(
            (Place.name.ilike(f'%{search}%')) |
            (Place.address.ilike(f'%{search}%')))
    
    places = query.all()
    
    return jsonify({
        'success': True,
        'count': len(places),
        'data': [place.to_dict() for place in places]}), 200


@places_bp.route('', methods=['POST'])
@token_required
def create_place(current_user):
    """create new place (authentication required)"""
    data = request.get_json()
    #check required fields
    required = ['name', 'address', 'latitude', 'longitude', 'type', 'rating']
    if not all(k in data for k in required):
        return jsonify({'success': False, 'error': 'Données manquantes'}), 400
    
    #use authenticated user
    place = Place(
        name=data['name'],
        address=data['address'],
        latitude=data['latitude'],
        longitude=data['longitude'],
        type=data['type'],
        rating=data.get('rating', 5),
        comment=data.get('comment', ''),
        created_by=current_user['user_id'])
    
    try:
        db.session.add(place)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        #if constraint violation (coordinates outside Paris)
        if 'check constraint' in str(e).lower() or 'paris' in str(e).lower():
            return jsonify({
                'success': False, 
                'error': 'Les coordonnées doivent être dans Paris'}), 400
        #other error
        return jsonify({
            'success': False, 
            'error': 'Erreur lors de la création'}), 500
    
    return jsonify({
        'success': True,
        'message': 'Lieu créé',
        'data': place.to_dict()}), 201  

@places_bp.route('/<int:place_id>', methods=['GET'])
def get_place(place_id):
    """get specific place by i"""
    place = Place.query.get(place_id)
    if not place:
        return jsonify({
            'success': False,
            'error': 'Lieu non trouvé'}), 404
    
    return jsonify({
        'success': True,
        'data': place.to_dict()}), 200

@places_bp.route('/<int:place_id>', methods=['PUT'])
@token_required
def update_place(current_user, place_id):
    """update existing place"""
    place = Place.query.get(place_id)
    if not place:
        return jsonify({
            'success': False,
            'error': 'Lieu non trouvé'}), 404
    data = request.get_json()
    # update provided fields
    if 'name' in data:
        place.name = data['name']
    if 'address' in data:
        place.address = data['address']
    if 'latitude' in data:
        place.latitude = data['latitude']
    if 'longitude' in data:
        place.longitude = data['longitude']
    if 'type' in data:
        place.type = data['type']
    if 'rating' in data:
        place.rating = data['rating']
    if 'comment' in data:
        place.comment = data['comment']
    
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        if 'check constraint' in str(e).lower():
            return jsonify({
                'success': False,
                'error': 'Données invalides'}), 400
        return jsonify({
            'success': False,
            'error': 'Erreur lors de la modification'}), 500
    
    return jsonify({
        'success': True,
        'message': 'Lieu modifié',
        'data': place.to_dict()}), 200

@places_bp.route('/<int:place_id>', methods=['DELETE'])
@token_required
def delete_place(current_user, place_id):
    """delete place"""
    place = Place.query.get(place_id)
    
    if not place:
        return jsonify({
            'success': False,
            'error': 'Lieu non trouvé'}), 404
    try:
        db.session.delete(place)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'Erreur lors de la suppression'}), 500
    
    return jsonify({
        'success': True,
        'message': 'Lieu supprimé'}), 200

@places_bp.route('/stats', methods=['GET'])
def get_stats():
    """get statistics about places"""
    total = Place.query.count()
    avg_rating = db.session.query(func.avg(Place.rating)).scalar() or 0
    by_type = db.session.query(
        Place.type,
        func.count(Place.id)).group_by(Place.type).all()
    
    return jsonify({
        'success': True,
        'data': {
            'total_places': total,
            'average_rating': round(float(avg_rating), 2),
            'by_type': {t: count for t, count in by_type}
        }
    }), 200