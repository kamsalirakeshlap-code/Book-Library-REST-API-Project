# Book Library REST API

A small REST API for managing a book library. The API is built with FastAPI and
stores data in SQLite, so books remain available across server restarts.

## Requirements

- Python 3.9 or newer
- pip

## Installation

From the project directory, create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run the server

```powershell
python -m uvicorn main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive API
documentation is available at `http://127.0.0.1:8000/docs`.

SQLite data is stored in `books.db` beside the application by default. To use
a different database file, set `BOOKS_DATABASE_PATH` before starting the
server.

## Run tests

```powershell
python -m pytest -v
```

## API endpoints

Every book has an integer `id`, a required `title`, a required `author`, and an
integer `year`. Request bodies for create and update must include all three
editable fields. Invalid JSON, missing fields, or invalid field values return
HTTP 400. A request for a nonexistent book returns HTTP 404.

| Method and path | Description | Example request | Example response |
|---|---|---|---|
| `GET /books` | List all books | `GET /books` | `200 OK`<br>`[{"id":1,"title":"The Hobbit","author":"J.R.R. Tolkien","year":1937}]` |
| `GET /books/{id}` | Get one book | `GET /books/1` | `200 OK`<br>`{"id":1,"title":"The Hobbit","author":"J.R.R. Tolkien","year":1937}` |
| `POST /books` | Create a book | `{"title":"Dune","author":"Frank Herbert","year":1965}` | `201 Created`<br>`{"id":2,"title":"Dune","author":"Frank Herbert","year":1965}` |
| `PUT /books/{id}` | Replace a book's editable fields | `PUT /books/2`<br>`{"title":"Dune Messiah","author":"Frank Herbert","year":1969}` | `200 OK`<br>`{"id":2,"title":"Dune Messiah","author":"Frank Herbert","year":1969}` |
| `DELETE /books/{id}` | Delete a book | `DELETE /books/2` | `204 No Content` |

### Example using curl

```powershell
curl.exe -X POST http://127.0.0.1:8000/books `
  -H "Content-Type: application/json" `
  -d '{"title":"Dune","author":"Frank Herbert","year":1965}'
```
