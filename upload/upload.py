from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from uuid import uuid4
from auth.model import User
from schema import UploadResponse
from upload.upload_service import process_uploaded_file
from auth.security import get_current_user
from logger import logger


router = APIRouter()

@router.post("/upload", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    try:
        logger.info(f"Received upload request from user: {current_user.username}, file: {file.filename}")
        
        response = await process_uploaded_file(file, current_user)
        
        logger.info(f"File processed and stored successfully: {file.filename}")
        return response

    except HTTPException as he:
        logger.warning(f"Handled HTTPException: {he.detail}")
        raise he
    except Exception as e:
        logger.exception(f"Unexpected error while processing upload: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during upload.")
