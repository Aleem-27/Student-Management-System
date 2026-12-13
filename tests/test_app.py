
import pytest
from app import create_app


@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / "test.db"
    app = create_app({
        "TESTING": True,
        "DATABASE": str(db_path),
        "SECRET_KEY": "test-secret"
    })

    return app.test_client()


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_add_student(client):
    response = client.post("/add", data={
        "name": "Ali",
        "email": "ali@example.com",
        "course": "Software Engineering"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Ali" in response.data


def test_update_student(client):
    client.post("/add", data={
        "name": "Ali",
        "email": "ali@example.com",
        "course": "Software Engineering"
    })

    response = client.post("/update/1", data={
        "name": "Ahmed",
        "email": "ahmed@example.com",
        "course": "Computer Science"
    }, follow_redirects=True)

    assert b"Ahmed" in response.data


def test_delete_student(client):
    client.post("/add", data={
        "name": "Ali",
        "email": "ali@example.com",
        "course": "Software Engineering"
    })

    response = client.post("/delete/1", follow_redirects=True)

    assert response.status_code == 200
    assert b"Ali" not in response.data
