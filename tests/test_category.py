"""
Tests for category management
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASSWORD = "Password123!"


def get_admin_cookies():
    """Helper to authenticate and return session cookies"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        }
    )
    return response.cookies


class TestCategory:
    """Category CRUD integration tests"""

    def test_create_category_unauthorized(self):
        """Test creating a category without authentication"""
        response = client.post(
            "/api/categories",
            json={
                "name": "Electronics",
                "description": "Electronic items"
            }
        )
        assert response.status_code == 401

    def test_create_category_success(self):
        """Test creating a category successfully as Admin"""
        cookies = get_admin_cookies()
        response = client.post(
            "/api/categories",
            json={
                "name": "Electronics",
                "description": "Electronic items"
            },
            cookies=cookies
        )
        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["name"] == "Electronics"
        assert data["description"] == "Electronic items"
        assert data["is_active"] is True

    def test_create_category_duplicate_name(self):
        """Test creating a category with an existing name"""
        cookies = get_admin_cookies()
        # Duplicate name Electronics
        response = client.post(
            "/api/categories",
            json={
                "name": "Electronics",
                "description": "Other electronics"
            },
            cookies=cookies
        )
        assert response.status_code == 400
        assert "Category name already exists" in response.json()["detail"]

    def test_get_categories(self):
        """Test retrieving all categories"""
        cookies = get_admin_cookies()
        response = client.get("/api/categories", cookies=cookies)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert any(item["name"] == "Electronics" for item in data)

    def test_get_category_by_id(self):
        """Test retrieving a single category by ID"""
        cookies = get_admin_cookies()
        # First find category ID of Electronics
        list_response = client.get("/api/categories", cookies=cookies)
        categories = list_response.json()
        category_id = next(c["id"] for c in categories if c["name"] == "Electronics")

        response = client.get(f"/api/categories/{category_id}", cookies=cookies)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == category_id
        assert data["name"] == "Electronics"

    def test_update_category(self):
        """Test updating a category as Admin"""
        cookies = get_admin_cookies()
        list_response = client.get("/api/categories", cookies=cookies)
        categories = list_response.json()
        category_id = next(c["id"] for c in categories if c["name"] == "Electronics")

        response = client.put(
            f"/api/categories/{category_id}",
            json={
                "name": "Updated Electronics",
                "description": "Updated Description",
                "is_active": False
            },
            cookies=cookies
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == category_id
        assert data["name"] == "Updated Electronics"
        assert data["description"] == "Updated Description"
        assert data["is_active"] is False

    def test_delete_category(self):
        """Test deleting a category as Admin"""
        cookies = get_admin_cookies()
        list_response = client.get("/api/categories", cookies=cookies)
        categories = list_response.json()
        category_id = next(c["id"] for c in categories if c["name"] == "Updated Electronics")

        # Delete
        delete_response = client.delete(f"/api/categories/{category_id}", cookies=cookies)
        assert delete_response.status_code == 204

        # Verify 404
        get_response = client.get(f"/api/categories/{category_id}", cookies=cookies)
        assert get_response.status_code == 404
