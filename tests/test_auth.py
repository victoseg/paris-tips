"""
Tests for authentication (registration, login, profile)
"""
import pytest

class TestRegistration:
    """tests for registration"""
    
    def test_register_success(self, client):
        """test successful registration"""
        response = client.post('/api/auth/register', json={
            'name': 'Alice Martin',
            'email': 'alice@example.com',
            'password': 'password123',
            'avatar_url': '👩'
        })
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['success'] is True
        assert 'token' in data
        assert data['user']['email'] == 'alice@example.com'
    
    def test_register_missing_fields(self, client):
        """test registration with missing fields"""
        response = client.post('/api/auth/register', json={
            'name': 'Bob',
            'email': 'bob@example.com'
            # no password
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['success'] is False
    
    def test_register_duplicate_email(self, client):
        """test registration with already used email"""
        # first registration
        client.post('/api/auth/register', json={
            'name': 'User1',
            'email': 'same@example.com',
            'password': 'password123'
        })
        
        # second registration with same email
        response = client.post('/api/auth/register', json={
            'name': 'User2',
            'email': 'same@example.com',
            'password': 'password456'
        })
        
        assert response.status_code == 409
        data = response.get_json()
        assert data['success'] is False
        assert 'déjà utilisé' in data['error']


class TestLogin:
    """tests for login"""
    
    def test_login_success(self, client):
        """test successful login"""
        # first create a user
        client.post('/api/auth/register', json={
            'name': 'Test User',
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        # then login
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'token' in data
        assert data['user']['email'] == 'test@example.com'
    
    def test_login_wrong_password(self, client):
        """test login with wrong password"""
        # create a user
        client.post('/api/auth/register', json={
            'name': 'Test User',
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        # attempt login with wrong password
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'wrongpassword'
        })
        
        assert response.status_code == 401
        data = response.get_json()
        assert data['success'] is False
    
    def test_login_nonexistent_user(self, client):
        """test login with nonexistent email"""
        response = client.post('/api/auth/login', json={
            'email': 'nonexistent@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 401
        data = response.get_json()
        assert data['success'] is False
    
    def test_login_missing_fields(self, client):
        """test login with missing fields"""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com'
            # no password
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['success'] is False


class TestProfile:
    """tests for user profile"""
    
    def test_get_profile_with_token(self, client, auth_headers):
        """test getting profile with valid token"""
        response = client.get('/api/auth/me', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'data' in data
        assert data['data']['email'] == 'test@example.com'
    
    def test_get_profile_without_token(self, client):
        """test getting profile without token"""
        response = client.get('/api/auth/me')
        
        assert response.status_code == 401
        data = response.get_json()
        assert data['success'] is False
    
    def test_get_profile_invalid_token(self, client):
        """test getting profile with invalid token"""
        response = client.get('/api/auth/me', headers={
            'Authorization': 'Bearer invalid_token_here'
        })
        
        assert response.status_code == 401
        data = response.get_json()
        assert data['success'] is False


class TestPasswordReset:
    """tests for password reset"""
    
    def test_forgot_password_existing_user(self, client):
        """test password reset request for existing user"""
        # create a user
        client.post('/api/auth/register', json={
            'name': 'Test User',
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        # request password reset
        response = client.post('/api/auth/forgot-password', json={
            'email': 'test@example.com'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
    
    def test_forgot_password_nonexistent_user(self, client):
        """test password reset request for nonexistent user"""
        response = client.post('/api/auth/forgot-password', json={
            'email': 'nonexistent@example.com'
        })
        
        # for security, always returns 200
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
    
    def test_forgot_password_missing_email(self, client):
        """test password reset request without email"""
        response = client.post('/api/auth/forgot-password', json={})
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['success'] is False