# PDF Reader QA API (FastAPI + Gemini + Chroma)

This project lets you:
- Upload large PDF files
- Convert them into chunks
- Create embeddings using Gemini
- Store vectors in ChromaDB
- Ask questions and get grounded answers from uploaded PDFs

## 1) Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create your environment file:

```bash
cp .env.example .env
```

Edit `.env` and set your real Google API key:

```env
GOOGLE_API_KEY=your_real_key
```

## 2) Run API

```bash
uvicorn app.main:app --reload
```

Server:
- API: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`

## 3) Ingest a PDF

```bash
curl -X POST "http://127.0.0.1:8000/ingest" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/absolute/path/to/your-file.pdf"
```

## 4) Ask questions

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the key conclusions in chapter 3?",
    "top_k": 5
  }'
```

## Notes for large PDFs
- Increase `CHUNK_SIZE` if text is very structured and long.
- Keep `CHUNK_OVERLAP` around 15-25% of chunk size.
- If answers are too short, increase `MAX_CONTEXT_CHUNKS`.
- Chroma vectors are persisted in `./data/chroma`.
