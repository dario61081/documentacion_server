import pytest
from flask import url_for

# Test documentation listing
def test_documentation_list(test_client, init_database):
    """Test documentation listing functionality"""
    response = test_client.get(url_for('documentacion.index'))
    assert response.status_code == 200
    assert b'Documentación' in response.data

# Test documentation creation
def test_create_documentation(test_client, init_database):
    """Test documentation creation functionality"""
    response = test_client.post(url_for('documentacion.crear'), data={
        'titulo': 'Test Doc',
        'contenido': 'Test content',
        'proyecto_id': 1
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b'Documentación creada exitosamente' in response.data
