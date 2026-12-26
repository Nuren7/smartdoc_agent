from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import cast

from src.database import get_db
from src.models import Document
from src.schemas import DocumentCreate, DocumentResponse, AskRequest, AskResponse
from src.services import groq_service

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/", response_model=DocumentResponse)
def create_document(document: DocumentCreate, db: Session = Depends(get_db)):
    summary = groq_service.generate_summary(document.content)
    sentiment = groq_service.analyze_sentiment(document.content)

    db_document = Document(
        title=document.title,
        content=document.content,
        summary=summary,
        sentiment=sentiment,
    )

    db.add(db_document)
    db.commit()
    db.refresh(db_document)

    return db_document


@router.get("/", response_model=list[DocumentResponse])
def list_all_documents(db: Session = Depends(get_db)):
    documents = db.query(Document).all()
    return documents


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document_by_id(document_id: int, db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with ID {document_id} not found.",
        )

    return document


@router.post("/{document_id}/ask", response_model=AskResponse)
def ask_question(
    document_id: int, ask_request: AskRequest, db: Session = Depends(get_db)
):
    db_doc = db.query(Document).filter(Document.id == document_id).first()

    if not db_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document with ID {document_id} not found.",
        )

    ai_result = groq_service.answer_question(db_doc.content, ask_request.prompt)

    return AskResponse(prompt_id=str(db_doc.id), **ai_result)
