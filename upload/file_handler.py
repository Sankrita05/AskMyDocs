import os
import tempfile
import uuid
import aiofiles
import boto3
from fastapi import HTTPException, UploadFile
from config.settings import settings
from logger import logger
from botocore.exceptions import BotoCoreError, ClientError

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

s3_client = boto3.client(
    "s3",
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    region_name=settings.AWS_REGION
)


# async def upload_file_to_s3(file: UploadFile, bucket_name: str, folder: str = "") -> str:
#     try:
#         file_extension = file.filename.split(".")[-1]
#         s3_key = f"{folder}/{uuid.uuid4()}.{file_extension}" if folder else f"{uuid.uuid4()}.{file_extension}"

#         # Read file into memory
#         file_content = await file.read()

#         # Upload to S3
#         s3_client.put_object(
#             Bucket=bucket_name,
#             Key=s3_key,
#             Body=file_content,
#             ContentType=file.content_type
#         )

#         return f"https://{bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{s3_key}"
#     except (BotoCoreError, ClientError) as e:
#         raise HTTPException(status_code=500, detail=f"S3 upload failed: {str(e)}")

def upload_to_s3(file_obj, bucket_name, s3_key):
    """Upload a file object to S3."""
    try:
        logger.info(f"Uploading file to S3 bucket '{bucket_name}' with key '{s3_key}'...")
        s3_client.upload_fileobj(file_obj, bucket_name, s3_key)
        file_url = f"https://{bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{s3_key}"
        logger.info(f"File uploaded successfully: {file_url}")
        return file_url
    except (BotoCoreError, ClientError) as e:
        logger.error(f"Failed to upload file to S3: {e}")
        raise

def download_from_s3(bucket_name, s3_key):
    """Download file from S3 to a temporary local file with proper extension."""
    try:
        logger.info(f"Downloading file from S3 bucket '{bucket_name}' with key '{s3_key}'...")
        
        # Extract extension from S3 key
        _, ext = os.path.splitext(s3_key)
        
        tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
        s3_client.download_fileobj(bucket_name, s3_key, tmp_file)
        tmp_file.close()
        
        logger.info(f"File downloaded successfully to temporary path: {tmp_file.name}")
        return tmp_file.name
    except (BotoCoreError, ClientError) as e:
        logger.error(f"Failed to download file from S3: {e}")
        raise

def delete_temp_file(path):
    """Delete local temp file."""
    try:
        os.remove(path)
        logger.info(f"Temporary file deleted: {path}")
    except FileNotFoundError:
        logger.warning(f"Temporary file not found for deletion: {path}")
    except Exception as e:
        logger.error(f"Failed to delete temporary file {path}: {e}")