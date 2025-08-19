import pytest
from flask import url_for
from models import GitRepository

# Test Git repository creation
def test_create_repository(test_client, init_database):
    """Test Git repository creation flow"""
    response = test_client.post(url_for('git.nuevo_repositorio'), data={
        'nombre': 'Test Repo',
        'propietario': 'testowner',
        'repositorio': 'testrepo',
        'tipo': 'github',
        'token_acceso': 'testtoken',
        'proyecto_id': 1
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b'Repositorio Git conectado exitosamente' in response.data
    assert GitRepository.query.filter_by(nombre='Test Repo').first() is not None

# Test repository listing
def test_repository_list(test_client, init_database):
    """Test repository listing functionality"""
    response = test_client.get(url_for('git.index'))
    assert response.status_code == 200
    assert b'Repositorios' in response.data
