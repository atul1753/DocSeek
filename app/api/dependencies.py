from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.repository import DocumentRepository
from app.db.session import get_db


def get_document_repository(db: Session = Depends(get_db)) -> DocumentRepository:
    return DocumentRepository(db)
