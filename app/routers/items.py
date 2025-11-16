"""API routes for book items."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db
from ..security import require_api_key

router = APIRouter(
    prefix="/items", tags=["items"], dependencies=[Depends(require_api_key)]
)


@router.post(
    "/", response_model=schemas.BookRead, status_code=status.HTTP_201_CREATED
)
def create_item(book_in: schemas.BookCreate, db: Session = Depends(get_db)):
    if crud.get_book_by_title(db, book_in.title):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Title already exists",
        )
    return crud.create_book(db, book_in)


@router.get("/", response_model=schemas.BookListResponse)
def list_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    author: str | None = Query(default=None),
    search: str | None = Query(
        default=None, description="Case-insensitive search in title"
    ),
    db: Session = Depends(get_db),
):
    items, total = crud.list_books(
        db, skip=skip, limit=limit, author=author, search=search
    )
    return {"items": items, "total": total}


@router.get("/{book_id}", response_model=schemas.BookRead)
def get_item(book_id: int, db: Session = Depends(get_db)):
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )
    return book


@router.put("/{book_id}", response_model=schemas.BookRead)
def update_item(
    book_id: int, book_in: schemas.BookUpdate, db: Session = Depends(get_db)
):
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )
    update_data = book_in.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data provided for update",
        )
    return crud.update_book(db, book, book_in)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(book_id: int, db: Session = Depends(get_db)):
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )
    crud.delete_book(db, book)
    return None
