from motor.motor_asyncio import AsyncIOMotorClient

from config.settings import settings


client = AsyncIOMotorClient(settings.MONGODB_URI)
db = client[settings.MONGODB_DB_NAME]
session_collection = db.chat_sessions

async def get_session_messages(session_id: str):
    session = await session_collection.find_one({"session_id": session_id})
    return session.get("messages", []) if session else []

async def save_message(session_id: str, role: str, content: str):
    await session_collection.update_one(
        {"session_id": session_id},
        {"$push": {"messages": {"role": role, "content": content}}},
        upsert=True
    )
