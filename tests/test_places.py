"""
Tests for places management
"""
import pytest

class TestPlacesPublic:
    """tests for public places endpoints"""
    
    def test_get_all_places(self, client):
        """test getting all places"""
        response = client.get('/api/places')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'data' in data
        assert isinstance(data['data'], list)
    
    def test_get_place_by_id(self, client, auth_headers):
        """test getting place by id"""
        # first create a place
        create_response = client.post('/api/places', 
            headers=auth_headers,
            json={
                'name': 'Le Petit Café',
                'address': '1 Rue de Paris, 75001 Paris',
                'latitude': 48.8566,
                'longitude': 2.3522,
                'type': 'cafe',
                'rating': 4,
                'comment': 'Super café !'
            }
        )
        place_id = create_response.get_json()['data']['id']
        
        # get the place
        response = client.get(f'/api/places/{place_id}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert data['data']['name'] == 'Le Petit Café'
    
    def test_get_nonexistent_place(self, client):
        """test getting nonexistent place"""
        response = client.get('/api/places/99999')
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['success'] is False


class TestPlacesAuthenticated:
    """tests for endpoints requiring authentication"""
    
    def test_create_place_success(self, client, auth_headers):
        """test creating place with authentication"""
        response = client.post('/api/places',
            headers=auth_headers,
            json={
                'name': 'Restaurant Test',
                'address': '10 Rue Test, 75001 Paris',
                'latitude': 48.8566,
                'longitude': 2.3522,
                'type': 'restaurant',
                'rating': 5,
                'comment': 'Excellent restaurant'
            }
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['success'] is True
        assert data['data']['name'] == 'Restaurant Test'
        assert data['data']['type'] == 'restaurant'
        assert data['data']['rating'] == 5
    
    def test_create_place_without_auth(self, client):
        """test creating place without authentication"""
        response = client.post('/api/places', json={
            'name': 'Test Place',
            'address': '1 Rue Test',
            'latitude': 48.8566,
            'longitude': 2.3522,
            'type': 'cafe',
            'rating': 4
        })
        
        assert response.status_code == 401
        data = response.get_json()
        assert data['success'] is False
    
    def test_create_place_missing_fields(self, client, auth_headers):
        """test creating place with missing fields"""
        response = client.post('/api/places',
            headers=auth_headers,
            json={
                'name': 'Test Place'
                # required fields missing
            }
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['success'] is False
    
    def test_create_place_invalid_rating(self, client, auth_headers):
        """test creating place with invalid rating"""
        response = client.post('/api/places',
            headers=auth_headers,
            json={
                'name': 'Test Place',
                'address': '1 Rue Test',
                'latitude': 48.8566,
                'longitude': 2.3522,
                'type': 'cafe',
                'rating': 10  # invalid rating (max 5)
            }
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['success'] is False
    
    def test_update_place_success(self, client, auth_headers):
        """test updating place"""
        # create a place
        create_response = client.post('/api/places',
            headers=auth_headers,
            json={
                'name': 'Original Name',
                'address': '1 Rue Test',
                'latitude': 48.8566,
                'longitude': 2.3522,
                'type': 'cafe',
                'rating': 3
            }
        )
        place_id = create_response.get_json()['data']['id']
        
        # update the place
        response = client.put(f'/api/places/{place_id}',
            headers=auth_headers,
            json={
                'name': 'Updated Name',
                'rating': 5
            }
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert data['data']['name'] == 'Updated Name'
        assert data['data']['rating'] == 5
    
    def test_update_place_without_auth(self, client, auth_headers):
        """test updating place without authentication"""
        # create a place
        create_response = client.post('/api/places',
            headers=auth_headers,
            json={
                'name': 'Test Place',
                'address': '1 Rue Test',
                'latitude': 48.8566,
                'longitude': 2.3522,
                'type': 'cafe',
                'rating': 3
            }
        )
        place_id = create_response.get_json()['data']['id']
        
        # attempt to update without auth
        response = client.put(f'/api/places/{place_id}', json={
            'name': 'Hacked Name'
        })
        
        assert response.status_code == 401
    
    def test_delete_place_success(self, client, auth_headers):
        """test deleting place"""
        # create a place
        create_response = client.post('/api/places',
            headers=auth_headers,
            json={
                'name': 'To Delete',
                'address': '1 Rue Test',
                'latitude': 48.8566,
                'longitude': 2.3522,
                'type': 'cafe',
                'rating': 3
            }
        )
        place_id = create_response.get_json()['data']['id']
        
        # delete the place
        response = client.delete(f'/api/places/{place_id}', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        
        # verify place no longer exists
        get_response = client.get(f'/api/places/{place_id}')
        assert get_response.status_code == 404
    
    def test_delete_place_without_auth(self, client, auth_headers):
        """test deleting place without authentication"""
        # create a place
        create_response = client.post('/api/places',
            headers=auth_headers,
            json={
                'name': 'Test Place',
                'address': '1 Rue Test',
                'latitude': 48.8566,
                'longitude': 2.3522,
                'type': 'cafe',
                'rating': 3
            }
        )
        place_id = create_response.get_json()['data']['id']
        
        # attempt to delete without auth
        response = client.delete(f'/api/places/{place_id}')
        
        assert response.status_code == 401
    
    def test_delete_nonexistent_place(self, client, auth_headers):
        """test deleting nonexistent place"""
        response = client.delete('/api/places/99999', headers=auth_headers)
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['success'] is False


class TestPlacesFiltering:
    """tests for place filters and search"""
    
    def test_filter_by_type(self, client, auth_headers):
        """test filtering by type"""
        # create multiple places of different types
        client.post('/api/places', headers=auth_headers, json={
            'name': 'Café Test', 'address': '1 Rue', 'latitude': 48.85,
            'longitude': 2.35, 'type': 'cafe', 'rating': 4
        })
        client.post('/api/places', headers=auth_headers, json={
            'name': 'Restaurant Test', 'address': '2 Rue', 'latitude': 48.86,
            'longitude': 2.36, 'type': 'restaurant', 'rating': 5
        })
        
        # get all places
        response = client.get('/api/places')
        data = response.get_json()
        
        # verify there are at least 2 places
        assert len(data['data']) >= 2
        
        # verify there are cafes and restaurants
        types = [place['type'] for place in data['data']]
        assert 'cafe' in types
        assert 'restaurant' in types