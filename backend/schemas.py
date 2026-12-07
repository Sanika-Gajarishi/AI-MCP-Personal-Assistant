from pydantic import BaseModel, Field

from datetime import datetime
from pydantic import BaseModel, Field

class ConversationResponse(BaseModel):
    id: str
    title: str
    created_at: datetime

class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: datetime

class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000,
        description="Message sent by the user"
    )
    session_id: str | None = None


class ChatResponse(BaseModel):
    response: str
    session_id: str