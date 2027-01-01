import requests
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from . import ai, models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Local AI-Powered CRUD API")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/notes", status_code=201)
def create_note(data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = models.Note(title=data.title, content=data.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.get("/notes")
def list_notes(db: Session = Depends(get_db)):
    return db.query(models.Note).all()


@app.get("/notes/{note_id}")
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@app.put("/notes/{note_id}")
def update_note(
    note_id: int,
    data: schemas.NoteIn,
    db: Session = Depends(get_db),
):
    note = db.get(models.Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.title = data.title
    note.content = data.content
    db.commit()
    db.refresh(note)
    return note


@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()
    return {"message": "Note deleted", "id": note_id}


@app.post("/ai/ask", status_code=201)
def ask_ai(data: schemas.Question, db: Session = Depends(get_db)):
    try:
        answer = ai.ask_model(data.question)
    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail=(
                "Ollama is not running or cannot be reached. "
                "Start it with: sudo systemctl start ollama"
            ),
        )
    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=503,
            detail="Ollama timed out while generating a response.",
        )
    except requests.exceptions.HTTPError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Ollama returned an error: {exc}",
        )
    except (requests.exceptions.RequestException, KeyError, ValueError) as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Failed to get a valid response from Ollama: {exc}",
        )

    record = models.QAHistory(question=data.question, answer=answer)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/ai/history")
def get_ai_history(db: Session = Depends(get_db)):
    return db.query(models.QAHistory).order_by(models.QAHistory.id.desc()).all()
