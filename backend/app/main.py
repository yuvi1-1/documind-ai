from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os

from app.rag_pipeline import DocumentError, generate_answer, process_document


app = FastAPI(
    title="DocuMind AI",
    description="AI-powered technical documentation assistant",
    version="1.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QuestionRequest(BaseModel):
    question: str
    chat_history: list = []


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "DocuMind AI"
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):

    try:
        result = generate_answer(
            request.question,
            request.chat_history
        )
    except DocumentError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {
        "question": request.question,
        "answer": result["answer"],
        "sources": result["sources"]
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    os.makedirs("documents", exist_ok=True)

    file_path = os.path.join("documents", os.path.basename(file.filename))

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    try:
        number_of_chunks = process_document(file_path)
    except DocumentError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {
        "message": "Document uploaded and indexed successfully",
        "filename": file.filename,
        "chunks": number_of_chunks
    }