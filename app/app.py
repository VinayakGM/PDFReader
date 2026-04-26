import os
import shutil
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from openai import responses

from app.constants import TEMP
from app.schemas import AskRequest, AskResponse
from app.services import answer_question, ensure_data_dirs, ingest_pdf

app = FastAPI(title="PDF QA with Gemini + Chroma", version="1.0.0")


@app.on_event("startup")
def startup_event() -> None:
    ensure_data_dirs()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ingest")
async def ingest(file: UploadFile = File(...)) -> str:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    safe_name = Path(file.filename).name
    save_path = os.path.join(TEMP, safe_name)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = ingest_pdf(save_path, safe_name)
    return 
    { message: "document ingested successfully",
      chunked_text : result
    }



@app.post("/ask")
def ask(payload: AskRequest):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    top_k = max(1, min(payload.top_k, 15))
    source = payload.source.strip() if payload.source else None
    response=answer_question(question=payload.question, top_k=top_k, source=source)
    return response



