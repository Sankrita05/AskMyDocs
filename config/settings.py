import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables or `.env` file.
    Defaults are provided for local development but should be overridden in production.
    """

    # ==========================
    # Project Metadata
    # ==========================
    PROJECT_NAME: str = "Document Upload and Vectorizer API"
    API_VERSION: str = "v1"

    # ==========================
    # Base Directories
    # ==========================
    BASE_DIR: Path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    UPLOAD_DIR: Path = os.path.join(BASE_DIR, "uploads")
    MODEL_DIR: Path = os.path.join(BASE_DIR, "models")
    CHROMA_DB_DIR: Path = os.path.join(BASE_DIR, "chroma_db")

    # ==========================
    # Model Settings
    # ==========================
    MODEL_NAME: str = "all-MiniLM-L6-v2"  # SentenceTransformer model

    # ==========================
    # ChromaDB Settings
    # ==========================
    COLLECTION_NAME: str = "document_embeddings"

    # ==========================
    # Security
    # ==========================
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # Default: 1 day

    # ==========================
    # External API Integrations
    # ==========================
    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_API_URL: str = "https://api.deepseek.com/v1/chat/completions"

    # ==========================
    # Database
    # ==========================
    MONGODB_URI: str
    MONGODB_DB_NAME: str

    # ==========================
    # S3 Bucket
    # ==========================

    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_REGION: str = "ap-south-1"
    AWS_S3_BUCKET: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def ensure_directories(self) -> None:
        """Create essential directories if they do not exist."""
        for directory in [self.UPLOAD_DIR, self.MODEL_DIR, self.CHROMA_DB_DIR]:
            directory.mkdir(parents=True, exist_ok=True)


# Instantiate and prepare settings
settings = Settings()
settings.ensure_directories()
