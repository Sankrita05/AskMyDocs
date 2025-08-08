import requests
from typing import List
from fastapi import HTTPException
from chatbot.prompts import load_prompt
from chatbot.session_store import get_session_messages, save_message
from chatbot.similarity import is_relevant
from config.settings import settings
from logger import logger

async def generate_response(session_id: str, query: str, role: str, language: str, context_chunks: List[str]) -> (str, List[str]):
    logger.info(f"Generating response for session: {session_id}")
    await save_message(session_id, "user", query)
    context = "\n".join(context_chunks)
    prompt = load_prompt(role, context, query, language)
    history = [{"role": "system", "content": prompt}] + await get_session_messages(session_id)

    headers = {
        "Authorization": f"Bearer {settings.DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": history,
        "temperature": 0.7
    }

    response = requests.post(settings.DEEPSEEK_API_URL, json=payload, headers=headers)
    if response.status_code != 200:
        logger.error(f"DeepSeek API Error: {response.text}")
        raise HTTPException(status_code=response.status_code, detail=response.text)

    assistant_reply = response.json()["choices"][0]["message"]["content"]
    await save_message(session_id, "assistant", assistant_reply)

    used_sources = [chunk for chunk in context_chunks if is_relevant(chunk, assistant_reply)]
    return assistant_reply, used_sources
