"""
Tests for user management
"""
import pytest

class TestUsers:
    """tests for user endpoints"""
    
    def test_get_all_users(self, client):
        """test getting all users"""
        # create some users
        client.post('/api/auth/register', json={
            'name': 'User 1',
            'email': 'user1@example.com',
            'password': 'password123'
        })
        client.post('/api/auth/register', json={
            'name': 'User 2',
            'email': 'user2@example.com',
            'password': 'password123'
        })
        
        # get all users
        response = client.get('/api/users')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'data' in data
        assert isinstance(data['data'], list)
        assert len(data['data']) >= 2
    
    def test_get_user_by_id(self, client, auth_headers):
        """test getting user by id"""
        # get logged in user
        me_response = client.get('/api/auth/me', headers=auth_headers)
        user_id = me_response.get_json()['data']['id']
        
        # get user by id
        response = client.get(f'/api/users/{user_id}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert data['data']['id'] == user_id
    
    def test_get_nonexistent_user(self, client):
        """test getting nonexistent user"""
        response = client.get('/api/users/99999')
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['success'] is False
    
    def test_user_data_structure(self, client):
        """test user data structure"""
        # create a user
        register_response = client.post('/api/auth/register', json={
            'name': 'Test User',
            'email': 'test@example.com',
            'password': 'password123',
            'avatar_url': '👤'
        })
        
        user_data = register_response.get_json()['user']
        
        # check required fields
        assert 'id' in user_data
        assert 'name' in user_data
        assert 'email' in user_data
        assert 'avatar_url' in user_data
        assert 'created_at' in user_data
        
        # verify password is NOT returned
        assert 'password' not in user_data
    
    def test_users_list_no_passwords(self, client, auth_headers):
        """test that user list does not contain passwords"""
        response = client.get('/api/users')
        
        data = response.get_json()
        users = data['data']
        
        # verify no user contains password
        for user in users:
            assert 'password' not in user
            assert 'email' in user
            assert 'name' in user