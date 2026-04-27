from logging import exception
import os
import shutil
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from openai import responses

from app.constants import TEMP
from app.schemas import AskRequest, AskResponse
from app.services import answer_question, ensure_data_dirs, ingest_pdf

app = FastAPI(title="PDF QA with Gemini + Chroma", version="1.0.0")

from app.logger import setup_logger
from app.middleware import logging_middleware
# Initialize logger
logger = setup_logger()

# Attach middleware
app.middleware("http")(logging_middleware)


@app.on_event("startup")
def startup_event() -> None:
    logger.info("Starting application...")
    ensure_data_dirs()
    logger.info("Startup completed")

@app.get("/health")
def health() -> dict:
    logger.info("servivce pdfreader is healthy")
    return {"status": "ok"}


@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    try:
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are supported.")

        safe_name = Path(file.filename).name
        save_path = os.path.join(TEMP, safe_name)
        with open(save_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = ingest_pdf(save_path, safe_name)
        logger.info(f"{safe_name} ingested succcesfully")
        return 
        { message: "document ingested successfully",
        chunked_text : result
        }
    except exception as e:
        logger.error(f"unexcepted error in ingest pdf : {str(e)}")
        return None



@app.post("/ask")
def ask(payload: AskRequest):
    try:
            
        if not payload.question.strip():
            logger.error(f"question cannot be empty")
            raise HTTPException(status_code=400, detail="Question cannot be empty.")
        top_k = max(1, min(payload.top_k, 15))
        source = payload.source.strip() if payload.source else None
        response=answer_question(question=payload.question, top_k=top_k, source=source)
        logger.info(f"Answer generated successfully : {response}")
        return response
    except Exception as e:
        logger.error(f"exception in getting response : {str(e)}")
        return None



