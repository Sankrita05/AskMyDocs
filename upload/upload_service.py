import uuid
from fastapi import UploadFile, HTTPException
from schema import UploadResponse
from auth.model import User
from upload.file_handler import delete_temp_file, download_from_s3, save_upload_file, upload_to_s3
from config.settings import settings
from upload.embedding_utils import get_embeddings, store_vector, split_into_chunks
from upload.ocr import extract_text
from logger import logger

async def process_uploaded_file(file: UploadFile, user: User) -> UploadResponse:
    # file_path = await save_upload_file(file, settings.UPLOAD_DIR)
    # Upload to S3 instead of saving locally
    # file_path = await upload_file_to_s3(file, settings.AWS_S3_BUCKET, folder="uploads")
    # Step 1: Upload to S3
    s3_key = f"uploads/{file.filename}"
    upload_to_s3(file.file, settings.AWS_S3_BUCKET, s3_key)
    logger.info(f"File uploaded to S3: {s3_key}")

    # Step 2: Download from S3 for processing
    temp_path = download_from_s3(settings.AWS_S3_BUCKET, s3_key)
    logger.info(f"File downloaded temporarily for processing: {temp_path}")

    try:
        text = extract_text(temp_path)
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
    finally:
        # Step 6: Clean up temp file
        delete_temp_file(temp_path)