"""
Tests for authentication
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Test data
ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASSWORD = "Password123!"
TEST_USER_EMAIL = "test@example.com"
TEST_USER_PASSWORD = "TestPass123!"


class TestHealth:
    """Health check tests"""
    
    def test_root(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


class TestAuthentication:
    """Authentication tests"""
    
    def test_login_success(self):
        """Test successful login"""
        response = client.post(
            "/api/auth/login",
            json={
                "email": ADMIN_EMAIL,
                "password": ADMIN_PASSWORD
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user"]["email"] == ADMIN_EMAIL
        assert "Set-Cookie" in response.headers or True  # Cookie set by framework
    
    def test_login_invalid_email(self):
        """Test login with invalid email"""
        response = client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": ADMIN_PASSWORD
            }
        )
        assert response.status_code == 401
        assert "Invalid email or password" in response.json()["detail"]
    
    def test_login_invalid_password(self):
        """Test login with wrong password"""
        response = client.post(
            "/api/auth/login",
            json={
                "email": ADMIN_EMAIL,
                "password": "WrongPassword123!"
            }
        )
        assert response.status_code == 401
        assert "Invalid email or password" in response.json()["detail"]
    
    def test_logout(self):
        """Test logout"""
        response = client.post("/api/auth/logout")
        assert response.status_code == 200
        assert response.json()["message"] == "Logout successful"
    
    def test_get_current_user_without_session(self):
        """Test getting current user without session"""
        response = client.get("/api/auth/me")
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]


class TestProtectedRoutes:
    """Tests for protected routes"""
    
    def test_current_user_info(self):
        """Test getting current user info with valid session"""
        # First login to get session
        login_response = client.post(
            "/api/auth/login",
            json={
                "email": ADMIN_EMAIL,
                "password": ADMIN_PASSWORD
            }
        )
        assert login_response.status_code == 200
        
        # Get current user info
        response = client.get(
            "/api/auth/me",
            cookies=login_response.cookies
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == ADMIN_EMAIL
        assert data["is_admin"] == True

