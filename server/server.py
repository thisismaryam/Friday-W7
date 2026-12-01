"""FRIDAY's server: /health, /chat, and the new task and chat routes, all backed by friday.db."""
import friday_db
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# --- Database: opened once at start to run migrations, then closed. Each route opens its own. ---
PATH = "friday.db"

_db = friday_db.connect(PATH)
friday_db.migrate(_db)
_db.close()


app = FastAPI()


# --- Schemas ---
class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    chat_id: int | None = None    # None when the Week 5 page leaves it out


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)


# --- Existing route ---
@app.get("/health")
def health():
    return {"status": "ok"}


# --- Tasks ---
@app.get("/tasks")
def get_tasks():
    db = friday_db.connect(PATH)
    try:
        return {"tasks": friday_db.list_tasks(db)}
    finally:
        db.close()


@app.post("/tasks")
def post_task(body: TaskIn):
    db = friday_db.connect(PATH)
    try:
        task_id = friday_db.add_task(db, body.title)
    finally:
        db.close()
    return {"id": task_id, "title": body.title, "done": False}


# --- Chats ---
@app.post("/chats")
def post_chat():
    db = friday_db.connect(PATH)
    try:
        chat_id = friday_db.add_chat(db)
    finally:
        db.close()
    return {"id": chat_id}


@app.get("/chats/{chat_id}/messages")
def get_messages(chat_id: int):
    db = friday_db.connect(PATH)
    try:
        return {"messages": friday_db.last_messages(db, chat_id)}
    finally:
        db.close()


# --- Chat with memory ---
@app.post("/chat")
def chat(body: ChatIn):
    db = friday_db.connect(PATH)
    try:
        if body.chat_id is None:
            chat_id = friday_db.start_chat(db, "me", body.message)
        else:
            chat_id = body.chat_id
            friday_db.add_message(db, chat_id, "me", body.message)

        reply = friday_reply(body.message)   # <-- your Week 6 model call goes here

        friday_db.add_message(db, chat_id, "friday", reply)
    finally:
        db.close()
    return {"reply": reply, "chat_id": chat_id}


def friday_reply(message: str) -> str:
    """Placeholder: swap in your Week 6 model call. Returns a plain string."""
    return "I hear you: " + message