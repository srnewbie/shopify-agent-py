from pydantic import BaseModel
from typing import Optional, Any

class ChatMessage(BaseModel):
    role: str
    content: str
    tool_call_id: Optional[str] = None
    name: Optional[str] = None
    tool_calls: Optional[Any] = None 