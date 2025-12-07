"""
Test configuration for Paris Tips
"""
import pytest
import sys
import os
from unittest.mock import patch

# add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# important: set environment variable BEFORE importing app
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
os.environ['TESTING'] = 'True'

from app.main import create_app
from app.models import db

@pytest.fixture
def app():
    """create flask application for tests"""
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SECRET_KEY': 'test-secret-key',
        'SMTP_SERVER': 'localhost',  # disable email sending in tests
    })
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """flask test client"""
    return app.test_client()

@pytest.fixture
def runner(app):
    """cli test runner"""
    return app.test_cli_runner()

@pytest.fixture
def auth_headers(client):
    """create user and return authentication headers"""
    # create test user
    response = client.post('/api/auth/register', json={
        'name': 'Test User',
        'email': 'test@example.com',
        'password': 'password123',
        'avatar_url': '👤'
    })
    
    data = response.get_json()
    
    # verify registration succeeded
    if 'token' not in data:
        print(f"Registration error: {data}")
        raise Exception(f"Registration failed: {data}")
    
    token = data['token']
    
    return {'Authorization': f'Bearer {token}'}

