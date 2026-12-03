import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from tasks.models import Task, Category

@pytest.fixture
def user(db):
    return User.objects.create_user(username="ali", password="Pass12345!")


@pytest.fixture
def client(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c

def test_create_task(client):
    response = client.post("/api/tasks/", {"title": "new task"})
    assert response.status_code == 201
    assert Task.objects.count() == 1


def test_short_title_rejected(client):
    response = client.post("/api/tasks/", {"title": "ab"})
    assert response.status_code == 400


def test_user_sees_only_own_tasks(client, user):
    other = User.objects.create_user(username="sara", password="pass12345!")
    Task.objects.create(title="secret",owner=other)
    Task.objects.create(title="my task",owner=user)

    response = client.get("/api/tasks/")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["title"] == "my task"

def test_cannot_access_other_users_task(client):
    other = User.objects.create_user(username="sara", password="Pass12345!")
    task = Task.objects.create(title="secret", owner=other)

    response = client.get(f"/api/tasks/{task.id}/")
    assert response.status_code == 404

def test_unauthenticated_rejected():
    anonymous = APIClient()

    response = anonymous.get("/api/tasks/")
    assert response.status_code in (401, 403)


def test_cannot_use_other_users_category(client):
    other = User.objects.create_user(username="sara", password="Pass12345!")
    cat = Category.objects.create(name="secret", owner=other)

    response = client.post("/api/tasks/", {"title": "task", "category": cat.id})

    assert response.status_code == (400)