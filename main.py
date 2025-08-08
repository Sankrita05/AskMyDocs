from fastapi import FastAPI
from auth.model import Base
from db.session import engine
from auth.auth_router import router as auth_router
from upload.upload import router as upload_router
from chatbot.chatbot import router as chatbot_router

app = FastAPI(title="Auth Service")

Base.metadata.create_all(bind=engine)

app.include_router(auth_router, prefix="/api", tags=["Auth"])
app.include_router(upload_router, prefix="/api", tags=["Upload"])
app.include_router(chatbot_router, prefix="/api", tags=["chatbot"])