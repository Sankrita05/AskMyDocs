import io
import os
import tempfile
import cv2
import easyocr
import pdfplumber
from pdf2image import convert_from_path
from typing import List
from logger import logger

# Initialize OCR reader globally
reader = easyocr.Reader(['en'], gpu=False)

def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext == ".txt":
        return extract_text_from_txt(file_path)
    elif ext in [".jpg", ".jpeg", ".png"]:
        return extract_text_from_image(file_path)
    elif ext in [".mp4", ".avi", ".mov", ".mkv"]:
        return extract_text_from_video(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

def extract_text_from_txt(file_path: str) -> str:
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger.error(f"Failed to read .txt file: {e}")
        raise ValueError(f"Failed to read .txt file: {e}")

def extract_text_from_pdf(file_path: str) -> str:
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                else:
                    image = page.to_image(resolution=300).original
                    img_byte_arr = io.BytesIO()
                    image.save(img_byte_arr, format='PNG')
                    ocr_result = reader.readtext(img_byte_arr.getvalue(), detail=0)
                    if ocr_result:
                        text += " ".join(ocr_result) + "\n"
    except Exception as e:
        logger.warning(f"pdfplumber failed: {e}. Falling back to OCR.")
        try:
            pages = convert_from_path(file_path)
            for page in pages:
                temp_path = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False).name
                page.save(temp_path, "JPEG")
                ocr_result = reader.readtext(temp_path, detail=0)
                if ocr_result:
                    text += " ".join(ocr_result) + "\n"
                os.remove(temp_path)
        except Exception as ocr_error:
            logger.error(f"OCR fallback failed: {ocr_error}")
            raise ValueError(f"PDF processing failed: {ocr_error}")
    return text.strip()

def extract_text_from_image(file_path: str) -> str:
    try:
        results = reader.readtext(file_path, detail=0)
        return " ".join(results)
    except Exception as e:
        logger.error(f"Failed to extract text from image: {e}")
        raise ValueError(f"Image processing failed: {e}")

def extract_text_from_video(file_path: str, sample_rate_sec: int = 2) -> str:
    text = []
    try:
        cap = cv2.VideoCapture(file_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video file: {file_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0:
            raise ValueError("Failed to get FPS from video.")

        frame_interval = int(fps * sample_rate_sec)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        for frame_num in range(0, frame_count, frame_interval):
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            success, frame = cap.read()
            if not success:
                continue

            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp:
                temp_path = temp.name
                cv2.imwrite(temp_path, frame)

            try:
                result = reader.readtext(temp_path, detail=0)
                if result:
                    text.append(" ".join(result))
            finally:
                os.remove(temp_path)

        cap.release()
        return "\n".join(text)

    except Exception as e:
        logger.error(f"Failed to extract text from video: {e}")
        raise ValueError(f"Video processing failed: {e}")
