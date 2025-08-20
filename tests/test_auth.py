import pytest
from flask import url_for
from models import Usuario

# Test authentication routes
def test_login(test_client, init_database):
    """Test user login functionality"""
    response = test_client.post(url_for('auth.login'), data={
        'username': 'testuser',
        'password': 'testpassword'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Dashboard' in response.data

# Test user creation
def test_user_creation(init_database):
    """Test user creation in database"""
    user = Usuario(username='testuser', email='test@example.com', nombre='Test User')
    user.set_password('testpassword')
    db.session.add(user)
    db.session.commit()
    
    assert Usuario.query.filter_by(username='testuser').first() is not None
