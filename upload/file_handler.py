import os
import aiofiles
from fastapi import UploadFile
from logger import logger

async def save_upload_file(file: UploadFile, upload_dir: str) -> str:
    os.makedirs(upload_dir, exist_ok=True)
    filename = file.filename.replace(" ", "_")
    file_path = os.path.join(upload_dir, filename)
    try:
        async with aiofiles.open(file_path, "wb") as out_file:
            while content := await file.read(1024 * 1024):  # 1 MB chunks
                await out_file.write(content)
        logger.info(f"File saved at {file_path}")
        return file_path
    except Exception as e:
        logger.exception(f"Failed to save file: {e}")