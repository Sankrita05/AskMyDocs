from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException

from auth.model import User
from auth.security import get_current_user
from chatbot.chat_service import generate_response
from chatbot.session_store import save_message
from chatbot.similarity import is_query_relevant_to_chunks
from schema import ChatRequest, ChatResponse
from logger import logger
from upload.embedding_utils import search_similar_chunks

router = APIRouter()

@router.post("/chat/ask", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest, current_user: User = Depends(get_current_user)):
    logger.info(f"Incoming chat request: role={payload.role}, user={current_user.username}")
    try:
        session_id = payload.session_id or str(uuid4())
        context_chunks = search_similar_chunks(payload.query)

        if not context_chunks or not is_query_relevant_to_chunks(payload.query, context_chunks):
            msg = "Sorry, no relevant response found."
            await save_message(session_id, "user", payload.query)
            await save_message(session_id, "system", msg)
            return ChatResponse(response=msg, session_id=session_id, sources=[])

        answer, sources_used = await generate_response(
            session_id=session_id,
            query=payload.query,
            role=payload.role,
            language=payload.language,
            context_chunks=context_chunks
        )
        return ChatResponse(response=answer, session_id=session_id, sources=sources_used)

    except Exception as e:
        logger.exception("Error in chat endpoint")
        raise HTTPException(status_code=500, detail=str(e))