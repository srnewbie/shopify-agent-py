from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import json
import os
from typing import List, Optional
from pydantic import BaseModel

from handlers.chat_handler import ChatHandler
from handlers.agent_card_handler import AgentCardHandler
from handlers.a2a_handler import A2AHandler

app = FastAPI(title="Shopify Agent", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Initialize handlers
chat_handler = ChatHandler()
agent_card_handler = AgentCardHandler()
a2a_handler = A2AHandler()

@app.get("/", response_class=HTMLResponse)
async def show_index(request: Request):
    """Show the main chat interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/chat")
async def handle_chat(
    user_input: str = Form(...),
    chat_history: Optional[str] = Form(None)
):
    """Handle chat requests from the web interface"""
    return await chat_handler.handle_chat(user_input, chat_history)

@app.get("/.well-known/agent.json")
async def handle_agent_card():
    """Return the agent card for A2A protocol"""
    return agent_card_handler.get_agent_card()

@app.post("/a2a/message")
async def handle_a2a_message(request: dict):
    """Handle A2A (Agent-to-Agent) messages"""
    return await a2a_handler.handle_message(request)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8090) 