import uuid
from fastapi import UploadFile, HTTPException
from schema import UploadResponse
from auth.model import User
from upload.file_handler import save_upload_file
from config.settings import settings
from upload.embedding_utils import get_embeddings, store_vector, split_into_chunks
from upload.ocr import extract_text
from logger import logger

async def process_uploaded_file(file: UploadFile, user: User) -> UploadResponse:
    file_path = await save_upload_file(file, settings.UPLOAD_DIR)
    
    text = extract_text(file_path)
    if not text.strip():
        logger.warning("No extractable text found in uploaded file.")
        raise HTTPException(status_code=400, detail="No extractable text found.")
    
    chunks = split_into_chunks(text, chunk_size=3)
    if not chunks:
        logger.warning("Text splitting failed: no valid chunks found.")
        raise HTTPException(status_code=400, detail="No valid text chunks found.")

    for chunk in chunks:
        embedding = get_embeddings(chunk)
        if embedding is None:
            logger.error("Embedding failed for a chunk.")
            raise HTTPException(status_code=500, detail="Embedding failed.")
        
        doc_id = str(uuid.uuid4())
        store_vector(doc_id, chunk, embedding)

    return UploadResponse(
        filename=file.filename,
        text=text
    )
