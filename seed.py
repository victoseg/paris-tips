"""
Seed script for Paris Tips
Fills the database with test users and places
"""
import sys
import os

# add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import create_app
from app.models import db, User, Place
from app.utils.password import hash_password
from datetime import datetime

def seed_database():
    """Fill database with test data"""
    
    app = create_app()
    
    with app.app_context():
        print("Cleaning database...")
        # delete all existing data
        Place.query.delete()
        User.query.delete()
        db.session.commit()
        
        print("Creating users...")
        
        # create test users
        users_data = [
            {
                'name': 'Alice',
                'email': 'alice@example.com',
                'password': 'password123',
                'avatar_url': '👩'
            },
            {
                'name': 'Bob',
                'email': 'bob@example.com',
                'password': 'password123',
                'avatar_url': '👨'
            },
            {
                'name': 'Charlie',
                'email': 'charlie@example.com',
                'password': 'password123',
                'avatar_url': '🧑'
            },
            {
                'name': 'Diana',
                'email': 'diana@example.com',
                'password': 'password123',
                'avatar_url': '👩‍🦰'
            }
        ]
        
        users = []
        for user_data in users_data:
            user = User(
                name=user_data['name'],
                email=user_data['email'],
                password=hash_password(user_data['password']),
                avatar_url=user_data['avatar_url']
            )
            db.session.add(user)
            users.append(user)
        
        db.session.commit()
        print(f"{len(users)} users created")
        
        print("Creating places...")
        
        # create realistic test places in Paris
        places_data = [
            # cafes
            {
                'name': 'Café de Flore',
                'address': '172 Boulevard Saint-Germain, 75006 Paris',
                'latitude': 48.8542,
                'longitude': 2.3320,
                'type': 'cafe',
                'rating': 5,
                'comment': 'Historic cafe in Saint-Germain-des-Pres, literary atmosphere',
                'created_by': users[0].id
            },
            {
                'name': 'Le Comptoir Général',
                'address': '80 Quai de Jemmapes, 75010 Paris',
                'latitude': 48.8710,
                'longitude': 2.3658,
                'type': 'cafe',
                'rating': 4,
                'comment': 'Eclectic museum-bar with African decor and garden',
                'created_by': users[1].id
            },
            {
                'name': 'Café des Deux Moulins',
                'address': '15 Rue Lepic, 75018 Paris',
                'latitude': 48.8845,
                'longitude': 2.3340,
                'type': 'cafe',
                'rating': 4,
                'comment': 'The cafe from Amelie Poulain movie',
                'created_by': users[2].id
            },
            
            # restaurants
            {
                'name': 'L\'As du Fallafel',
                'address': '34 Rue des Rosiers, 75004 Paris',
                'latitude': 48.8575,
                'longitude': 2.3594,
                'type': 'restaurant',
                'rating': 5,
                'comment': 'Best falafel in Paris, always crowded!',
                'created_by': users[0].id
            },
            {
                'name': 'Bouillon Chartier',
                'address': '7 Rue du Faubourg Montmartre, 75009 Paris',
                'latitude': 48.8721,
                'longitude': 2.3428,
                'type': 'restaurant',
                'rating': 4,
                'comment': 'Historic restaurant, affordable French cuisine',
                'created_by': users[1].id
            },
            {
                'name': 'Le Relais de l\'Entrecôte',
                'address': '15 Rue Marbeuf, 75008 Paris',
                'latitude': 48.8687,
                'longitude': 2.3048,
                'type': 'restaurant',
                'rating': 5,
                'comment': 'Unlimited steak-frites, delicious secret sauce',
                'created_by': users[2].id
            },
            {
                'name': 'Chez Janou',
                'address': '2 Rue Roger Verlomme, 75003 Paris',
                'latitude': 48.8560,
                'longitude': 2.3650,
                'type': 'restaurant',
                'rating': 4,
                'comment': 'Authentic Provencal cuisine, great terrace',
                'created_by': users[3].id
            },
            
            # bars
            {
                'name': 'Le Perchoir',
                'address': '14 Rue Crespin du Gast, 75011 Paris',
                'latitude': 48.8638,
                'longitude': 2.3813,
                'type': 'bar',
                'rating': 5,
                'comment': 'Rooftop with panoramic view of Paris',
                'created_by': users[0].id
            },
            {
                'name': 'Candelaria',
                'address': '52 Rue de Saintonge, 75003 Paris',
                'latitude': 48.8625,
                'longitude': 2.3625,
                'type': 'bar',
                'rating': 5,
                'comment': 'Cocktail bar hidden behind a taco restaurant',
                'created_by': users[1].id
            },
            {
                'name': 'Le Syndicat',
                'address': '51 Rue du Faubourg Saint-Denis, 75010 Paris',
                'latitude': 48.8730,
                'longitude': 2.3540,
                'type': 'bar',
                'rating': 4,
                'comment': 'Bar specializing in French spirits',
                'created_by': users[2].id
            },
            
            # clubs
            {
                'name': 'Rex Club',
                'address': '5 Boulevard Poissonnière, 75002 Paris',
                'latitude': 48.8707,
                'longitude': 2.3479,
                'type': 'club',
                'rating': 5,
                'comment': 'Iconic club of Parisian electronic scene',
                'created_by': users[0].id
            },
            {
                'name': 'Concrete',
                'address': 'Port de la Rapée, 75012 Paris',
                'latitude': 48.8423,
                'longitude': 2.3745,
                'type': 'club',
                'rating': 4,
                'comment': 'Club on a barge, techno and house',
                'created_by': users[1].id
            },
            
            # cultural places
            {
                'name': 'Musée d\'Orsay',
                'address': '1 Rue de la Légion d\'Honneur, 75007 Paris',
                'latitude': 48.8600,
                'longitude': 2.3266,
                'type': 'culturel',
                'rating': 5,
                'comment': 'Impressionism and post-impressionism, magnificent building',
                'created_by': users[0].id
            },
            {
                'name': 'Centre Pompidou',
                'address': 'Place Georges-Pompidou, 75004 Paris',
                'latitude': 48.8606,
                'longitude': 2.3522,
                'type': 'culturel',
                'rating': 5,
                'comment': 'Modern art museum, unique architecture',
                'created_by': users[1].id
            },
            {
                'name': 'Sainte-Chapelle',
                'address': '8 Boulevard du Palais, 75001 Paris',
                'latitude': 48.8554,
                'longitude': 2.3450,
                'type': 'culturel',
                'rating': 5,
                'comment': 'Spectacular Gothic stained glass, medieval jewel',
                'created_by': users[2].id
            },
            {
                'name': 'Parc des Buttes-Chaumont',
                'address': 'Rue Manin, 75019 Paris',
                'latitude': 48.8799,
                'longitude': 2.3831,
                'type': 'culturel',
                'rating': 4,
                'comment': 'Romantic park with temple and lake, ideal for picnic',
                'created_by': users[3].id
            },
            {
                'name': 'La Cinémathèque française',
                'address': '51 Rue de Bercy, 75012 Paris',
                'latitude': 48.8365,
                'longitude': 2.3850,
                'type': 'culturel',
                'rating': 5,
                'comment': 'Cinema museum and classic film screenings',
                'created_by': users[0].id
            },
            
            # other places
            {
                'name': 'Marché des Enfants Rouges',
                'address': '39 Rue de Bretagne, 75003 Paris',
                'latitude': 48.8635,
                'longitude': 2.3640,
                'type': 'autre',
                'rating': 5,
                'comment': 'Oldest covered market in Paris, international food court',
                'created_by': users[1].id
            },
            {
                'name': 'Shakespeare and Company',
                'address': '37 Rue de la Bûcherie, 75005 Paris',
                'latitude': 48.8525,
                'longitude': 2.3474,
                'type': 'autre',
                'rating': 5,
                'comment': 'Legendary English bookstore, bohemian atmosphere',
                'created_by': users[2].id
            },
            {
                'name': 'Merci',
                'address': '111 Boulevard Beaumarchais, 75003 Paris',
                'latitude': 48.8604,
                'longitude': 2.3670,
                'type': 'autre',
                'rating': 4,
                'comment': 'Design concept store with cafe and bookstore',
                'created_by': users[3].id
            }
        ]
        
        places = []
        for place_data in places_data:
            place = Place(
                name=place_data['name'],
                address=place_data['address'],
                latitude=place_data['latitude'],
                longitude=place_data['longitude'],
                type=place_data['type'],
                rating=place_data['rating'],
                comment=place_data['comment'],
                created_by=place_data['created_by']
            )
            db.session.add(place)
            places.append(place)
        
        db.session.commit()
        print(f"{len(places)} places created")
        
        # statistics
        print("\n" + "="*50)
        print("DATABASE INITIALIZED SUCCESSFULLY")
        print("="*50)
        print(f"\nUsers created: {len(users)}")
        for user in users:
            user_places_count = Place.query.filter_by(created_by=user.id).count()
            print(f"  - {user.name} ({user.email}): {user_places_count} places")
        
        print(f"\nPlaces created: {len(places)}")
        types_count = db.session.query(
            Place.type,
            db.func.count(Place.id)
        ).group_by(Place.type).all()
        
        for place_type, count in types_count:
            print(f"  - {place_type}: {count}")
        
        print("\n" + "="*50)
        print("LOGIN CREDENTIALS")
        print("="*50)
        print("\nYou can login with:")
        for user_data in users_data:
            print(f"  Email: {user_data['email']}")
            print(f"  Password: {user_data['password']}")
            print()

if __name__ == '__main__':
    try:
        seed_database()
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)