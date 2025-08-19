import pytest
from flask import url_for
from models import Proyecto

# Test project creation
def test_create_project(test_client, init_database):
    """Test project creation functionality"""
    response = test_client.post(url_for('proyecto.crear'), data={
        'nombre': 'Test Project',
        'descripcion': 'Test Description',
        'empresa_id': 1
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b'Proyecto creado exitosamente' in response.data
    assert Proyecto.query.filter_by(nombre='Test Project').first() is not None

# Test project listing
def test_project_list(test_client, init_database):
    """Test project listing functionality"""
    response = test_client.get(url_for('proyecto.index'))
    assert response.status_code == 200
    assert b'Proyectos' in response.data
