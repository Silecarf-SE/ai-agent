from fastapi import FastAPI
from pydantic import BaseModel

from app.rag import ask_rag

app = FastAPI()

chat_history = []


class ChatRequest(BaseModel):
    question: str


@app.get("/")
def root():
    return {
        "message": "RAG Server Running"
    }


@app.post("/chat")
def chat(req: ChatRequest):

    answer = ask_rag(
        query=req.question,
        chat_history=chat_history
    )

    chat_history.append(f"사용자: {req.question}")
    chat_history.append(f"AI: {answer}")

    return {
        "question": req.question,
        "answer": answer,
        "history_count": len(chat_history)
    }


@app.post("/chat/reset")
def reset_chat():

    chat_history.clear()

    return {
        "message": "chat history reset"
    }