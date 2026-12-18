import pytest
from fastapi.testclient import TestClient

import database
from main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "test_books.db")
    with TestClient(app) as test_client:
        yield test_client


def create_sample_book(client):
    response = client.post(
        "/books",
        json={"title": "The Hobbit", "author": "J.R.R. Tolkien", "year": 1937},
    )
    assert response.status_code == 201
    return response.json()


def test_get_books_returns_created_books(client):
    book = create_sample_book(client)

    response = client.get("/books")

    assert response.status_code == 200
    assert response.json() == [book]


def test_get_book_by_id(client):
    book = create_sample_book(client)

    response = client.get(f"/books/{book['id']}")

    assert response.status_code == 200
    assert response.json() == book


def test_get_book_returns_404_for_missing_id(client):
    response = client.get("/books/999")

    assert response.status_code == 404


def test_create_book(client):
    response = client.post(
        "/books",
        json={"title": "Dune", "author": "Frank Herbert", "year": 1965},
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Dune",
        "author": "Frank Herbert",
        "year": 1965,
    }


@pytest.mark.parametrize(
    "payload",
    [
        {"author": "Frank Herbert", "year": 1965},
        {"title": "Dune", "year": 1965},
        {"title": "Dune", "author": "Frank Herbert"},
        {"title": "Dune", "author": "Frank Herbert", "year": "not-a-number"},
        {"title": "Dune", "author": "Frank Herbert", "year": 1965.5},
        {"title": "", "author": "Frank Herbert", "year": 1965},
    ],
)
def test_create_book_rejects_invalid_fields(client, payload):
    response = client.post("/books", json=payload)

    assert response.status_code == 400


def test_create_book_rejects_invalid_json(client):
    response = client.post(
        "/books",
        content='{"title": ',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400


def test_update_book(client):
    book = create_sample_book(client)
    updated = {"title": "Dune", "author": "Frank Herbert", "year": 1965}

    response = client.put(f"/books/{book['id']}", json=updated)

    assert response.status_code == 200
    assert response.json() == {"id": book["id"], **updated}


def test_update_book_returns_404_for_missing_id(client):
    response = client.put(
        "/books/999",
        json={"title": "Dune", "author": "Frank Herbert", "year": 1965},
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"title": "Dune", "author": "Frank Herbert"},
        {"title": "Dune", "author": "Frank Herbert", "year": "unknown"},
    ],
)
def test_update_book_rejects_invalid_fields(client, payload):
    book = create_sample_book(client)

    response = client.put(f"/books/{book['id']}", json=payload)

    assert response.status_code == 400


def test_update_book_rejects_invalid_json(client):
    book = create_sample_book(client)

    response = client.put(
        f"/books/{book['id']}",
        content="{",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400


def test_delete_book(client):
    book = create_sample_book(client)

    response = client.delete(f"/books/{book['id']}")

    assert response.status_code == 204
    assert client.get(f"/books/{book['id']}").status_code == 404


def test_delete_book_returns_404_for_missing_id(client):
    response = client.delete("/books/999")

    assert response.status_code == 404


def test_books_persist_across_clients(client, tmp_path, monkeypatch):
    book = create_sample_book(client)
    database_path = database.DATABASE_PATH
    client.close()

    with TestClient(app) as second_client:
        response = second_client.get(f"/books/{book['id']}")

    assert database_path == tmp_path / "test_books.db"
    assert response.status_code == 200
    assert response.json() == book
