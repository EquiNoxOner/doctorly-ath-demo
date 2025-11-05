import pytest
from app import app

@pytest.fixture
def client():
    """test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_home_endpoint(client):
    """test home endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['message'] == 'Welcome to Doctorly DevOps Demo App'
    assert json_data['status'] == 'healthy'
    assert 'version' in json_data

def test_health_endpoint(client):
    """health check"""
    response = client.get('/health')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'ok'
    assert json_data['service'] == 'doctorly-api'

def test_info_endpoint(client):
    response = client.get('/api/info')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['app'] == 'Doctorly Demo'
    assert 'environment' in json_data
    assert 'python_version' in json_data

def test_invalid_endpoint(client):
    """test 404"""
    response = client.get('/invalid-endpoint')
    assert response.status_code == 404
