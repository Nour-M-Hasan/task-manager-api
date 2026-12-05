import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient


@pytest.fixture
def api():
    return APIClient()


def test_register_success(api, db):
    response = api.post("/api/auth/register/", {
        "username": "newuser",
        "email": "new@example.com",
        "password": "Strong#Pass2026",
    })
    assert response.status_code == 201
    assert "password" not in response.data
    assert User.objects.filter(username="newuser").exists()


def test_register_password_is_hashed(api, db):
    api.post("/api/auth/register/", {
        "username": "newuser",
        "password": "Strong#Pass2026",
    })
    user = User.objects.get(username="newuser")
    assert user.password != "Strong#Pass2026"
    assert user.check_password("Strong#Pass2026")


def test_register_weak_password_rejected(api, db):
    response = api.post("/api/auth/register/", {
        "username": "newuser",
        "password": "12345678",
    })
    assert response.status_code == 400


def test_register_duplicate_username_rejected(api, db):
    new_user = User.objects.create_user(username="ali", password="Strong#Pass2026")
    response = api.post("/api/auth/register/", {
      "username": "ali",
      "password": "Another#Pass2027",  
    })
    assert response.status_code == 400

#to check
def test_login_returns_tokens(api, db):
    new_user = User.objects.create_user(username="ali", password="Strong#Pass2026")
    response = api.post("/api/auth/login/", {
        "username": "ali",
        "password": "Strong#Pass2026",
    })  
    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


def test_login_wrong_password_rejected(api, db):
    new_user = User.objects.create_user(username="ali", password="Strong#Pass2026")
    response = api.post("/api/auth/login/", {
                "username": "ali",
                "password": "Strong#Pass202",
    })
    assert response.status_code == 401


def test_token_grants_access_to_tasks(api, db):
    User.objects.create_user(username="ali", password="Strong#Pass2026")
    login_response = api.post("/api/auth/login/", {
        "username": "ali",
        "password": "Strong#Pass2026",
    })
    assert login_response.status_code == 200
    access = login_response.data["access"]
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    response = api.get("/api/tasks/")
    assert response.status_code == 200