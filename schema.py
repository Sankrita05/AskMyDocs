from typing import List, Optional
from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class UploadResponse(BaseModel):
    filename: str
    text: str
    
class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None
    role: str
    language: Optional[str] = "English"

class ChatResponse(BaseModel):
    response: str
    session_id: str
    sources: List[str] = []