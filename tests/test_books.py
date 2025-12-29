"""Tests for book endpoints."""

import pytest
from app.models.book import Book, Author
from app.models import db


@pytest.fixture
def test_author(app):
    """Create test author."""
    with app.app_context():
        author = Author(name="Test Author", biography="A test author")
        db.session.add(author)
        db.session.commit()
        return author


@pytest.fixture
def test_book(app, test_author):
    """Create test book."""
    with app.app_context():
        book = Book(
            title="Test Book",
            author_id=test_author.id,
            file_path="/uploads/test.pdf",
            genre="Fiction",
            pages=300,
            is_published=True,
        )
        db.session.add(book)
        db.session.commit()
        return book


def test_list_books(client, test_book):
    """Test listing books."""
    response = client.get("/api/books/")
    
    assert response.status_code == 200
    assert "books" in response.json
    assert len(response.json["books"]) > 0


def test_get_book(client, test_book):
    """Test getting single book."""
    response = client.get(f"/api/books/{test_book.id}")
    
    assert response.status_code == 200
    assert response.json["title"] == "Test Book"


def test_get_nonexistent_book(client):
    """Test getting non-existent book."""
    response = client.get("/api/books/nonexistent-id")
    
    assert response.status_code == 404


def test_search_books(client, test_book):
    """Test book search."""
    response = client.get("/api/books/search?q=Test")
    
    assert response.status_code == 200
    assert "items" in response.json
    assert len(response.json["items"]) > 0


def test_search_books_no_query(client):
    """Test search without query."""
    response = client.get("/api/books/search")
    
    assert response.status_code == 400


def test_get_popular_books(client, test_book):
    """Test getting popular books."""
    response = client.get("/api/books/popular")
    
    assert response.status_code == 200
    assert "books" in response.json


def test_create_review(client, test_user, test_book):
    """Test creating a book review."""
    # Login first
    login_response = client.post("/api/auth/login", json={
        "username": "testuser",
        "password": "TestPassword123!",
    })
    
    access_token = login_response.json["access_token"]
    
    # Create review
    response = client.post(
        f"/api/books/{test_book.id}/reviews",
        json={
            "rating": 4,
            "title": "Great Book!",
            "content": "I really enjoyed this book.",
        },
        headers={"Authorization": f"Bearer {access_token}"}
    )
    
    assert response.status_code == 201
    assert response.json["review"]["rating"] == 4
