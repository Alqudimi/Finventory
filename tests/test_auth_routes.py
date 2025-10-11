import pytest
from backend.models.user import UserRole


class TestAuthRoutes:
    def test_register_user(self, client):
        response = client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@test.com",
                "full_name": "New User",
                "password": "password123",
                "role": "ADMIN"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@test.com"
        assert "password" not in data
    
    def test_register_duplicate_username(self, client, admin_user):
        response = client.post(
            "/api/auth/register",
            json={
                "username": admin_user.username,
                "email": "another@test.com",
                "full_name": "Another User",
                "password": "password123",
                "role": "ADMIN"
            }
        )
        
        assert response.status_code == 400
    
    def test_login_success(self, client, admin_user):
        response = client.post(
            "/api/auth/login",
            data={
                "username": "admin_test",
                "password": "admin123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_wrong_password(self, client, admin_user):
        response = client.post(
            "/api/auth/login",
            data={
                "username": "admin_test",
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 401
    
    def test_login_nonexistent_user(self, client):
        response = client.post(
            "/api/auth/login",
            data={
                "username": "nonexistent",
                "password": "password"
            }
        )
        
        assert response.status_code == 401
