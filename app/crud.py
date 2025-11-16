"""Data access helpers."""

from __future__ import annotations

from time import time

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from . import models, schemas
from .services import generate_catalog_code


def _apply_common_filters(
    stmt: Select[tuple[models.Book]],
    *,
    author: str | None,
    search: str | None,
) -> Select[tuple[models.Book]]:
    stmt = stmt.where(models.Book.is_active.is_(True))
    if author:
        stmt = stmt.where(models.Book.author == author)
    if search:
        stmt = stmt.where(models.Book.title.ilike(f"%{search}%"))
    return stmt


def list_books(
    db: Session,
    *,
    skip: int = 0,
    limit: int = 10,
    author: str | None = None,
    search: str | None = None,
) -> tuple[list[models.Book], int]:
    base_stmt = select(models.Book).order_by(
        models.Book.created_at.desc(), models.Book.id.desc()
    )
    base_stmt = _apply_common_filters(base_stmt, author=author, search=search)
    total_stmt = select(func.count()).select_from(base_stmt.subquery())

    items = db.execute(base_stmt.offset(skip).limit(limit)).scalars().all()
    total = db.execute(total_stmt).scalar_one()
    return items, total


def count_books_by_author(db: Session, author: str) -> int:
    stmt = (
        select(func.count(models.Book.id))
        .where(models.Book.author == author)
        .where(models.Book.is_active.is_(True))
    )
    return db.execute(stmt).scalar_one()


def get_book(db: Session, book_id: int) -> models.Book | None:
    stmt = select(models.Book).where(
        models.Book.id == book_id,
        models.Book.is_active.is_(True),
    )
    return db.execute(stmt).scalar_one_or_none()


def get_book_by_title(db: Session, title: str) -> models.Book | None:
    stmt = select(models.Book).where(models.Book.title == title)
    return db.execute(stmt).scalar_one_or_none()


def create_book(db: Session, book_in: schemas.BookCreate) -> models.Book:
    temp_code = generate_catalog_code(int(time() * 1000))
    txn = db.begin_nested() if db.in_transaction() else db.begin()
    with txn:
        book = models.Book(
            title=book_in.title,
            author=book_in.author,
            description=book_in.description,
            code=temp_code,
        )
        db.add(book)
        db.flush()
        book.code = generate_catalog_code(book.id)
    db.refresh(book)
    return book


def update_book(
    db: Session, book: models.Book, book_in: schemas.BookUpdate
) -> models.Book:
    update_data = book_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(book, field, value)
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book: models.Book) -> None:
    book.is_active = False
    db.add(book)
    db.commit()
