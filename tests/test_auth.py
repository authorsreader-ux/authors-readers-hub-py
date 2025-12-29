"""Tests for authentication endpoints."""

import pytest
from flask_jwt_extended import decode_token


def test_register_user(client):
    """Test user registration."""
    response = client.post("/api/auth/register", json={
        "username": "newuser",
        "email": "newuser@example.com",
        "password": "NewPassword123!",
        "first_name": "New",
        "last_name": "User",
    })
    
    assert response.status_code == 201
    assert response.json["user"]["username"] == "newuser"
    assert "access_token" in response.json
    assert "refresh_token" in response.json


def test_register_user_missing_fields(client):
    """Test registration with missing fields."""
    response = client.post("/api/auth/register", json={
        "username": "newuser",
        "email": "newuser@example.com",
    })
    
    assert response.status_code == 400
    assert "error" in response.json


def test_login_user(client, test_user, app):
    """Test user login."""
    response = client.post("/api/auth/login", json={
        "username": "testuser",
        "password": "TestPassword123!",
    })
    
    assert response.status_code == 200
    assert response.json["user"]["username"] == "testuser"
    assert "access_token" in response.json


def test_login_invalid_password(client, test_user):
    """Test login with invalid password."""
    response = client.post("/api/auth/login", json={
        "username": "testuser",
        "password": "WrongPassword123!",
    })
    
    assert response.status_code == 401
    assert "error" in response.json


def test_refresh_token(client, test_user):
    """Test token refresh."""
    # First login
    login_response = client.post("/api/auth/login", json={
        "username": "testuser",
        "password": "TestPassword123!",
    })
    
    refresh_token = login_response.json["refresh_token"]
    
    # Refresh token
    response = client.post(
        "/api/auth/refresh",
        headers={"Authorization": f"Bearer {refresh_token}"}
    )
    
    assert response.status_code == 200
    assert "access_token" in response.json


def test_change_password(client, test_user):
    """Test password change."""
    # Login first
    login_response = client.post("/api/auth/login", json={
        "username": "testuser",
        "password": "TestPassword123!",
    })
    
    access_token = login_response.json["access_token"]
    
    # Change password
    response = client.post(
        "/api/auth/change-password",
        json={
            "old_password": "TestPassword123!",
            "new_password": "NewPassword456!",
        },
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    assert response.status_code == 200
    assert response.json["message"] == "Password changed successfully"
