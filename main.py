from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import database
from models import Book, BookCreate


@asynccontextmanager
async def lifespan(_: FastAPI):
    database.initialize_database()
    yield


app = FastAPI(title="Book Library REST API", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _: Request, exception: RequestValidationError
) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": exception.errors()})


@app.get("/books", response_model=list[Book])
def list_books() -> list[dict[str, Any]]:
    with database.get_connection() as connection:
        rows = connection.execute(
            "SELECT id, title, author, year FROM books ORDER BY id"
        ).fetchall()
    return [dict(row) for row in rows]


@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int) -> dict[str, Any]:
    with database.get_connection() as connection:
        row = connection.execute(
            "SELECT id, title, author, year FROM books WHERE id = ?", (book_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return dict(row)


@app.post("/books", response_model=Book, status_code=201)
def create_book(book: BookCreate) -> dict[str, Any]:
    with database.get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
            (book.title, book.author, book.year),
        )
        book_id = cursor.lastrowid
    return {"id": book_id, **book.model_dump()}


@app.put("/books/{book_id}", response_model=Book)
def update_book(book_id: int, book: BookCreate) -> dict[str, Any]:
    with database.get_connection() as connection:
        cursor = connection.execute(
            "UPDATE books SET title = ?, author = ?, year = ? WHERE id = ?",
            (book.title, book.author, book.year, book_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Book not found")
        row = connection.execute(
            "SELECT id, title, author, year FROM books WHERE id = ?", (book_id,)
        ).fetchone()
    return dict(row)


@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int) -> Response:
    with database.get_connection() as connection:
        cursor = connection.execute("DELETE FROM books WHERE id = ?", (book_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Book not found")
    return Response(status_code=204)
