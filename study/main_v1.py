from fastapi import FastAPI

from app.rag import ask_rag
from pydantic import BaseModel

app = FastAPI()


@app.get("/")
def root():

    return {
        "message": "RAG Server Running"
    }

class ChatRequest(BaseModel):
    question: str

@app.post("/chat")
def chat(req: ChatRequest):

    answer = ask_rag(req.question)

    return {
        "question": req.question,
        "answer": answer
    }