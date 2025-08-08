import os
import numpy as np
import chromadb
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer
import torch
from transformers import AutoModel, AutoTokenizer
from logger import logger
from config.settings import settings


# ========================== Load Sentence Transformer Model ==========================

def load_model(model_name: str, model_dir: str) -> SentenceTransformer:
    model_path = os.path.join(model_dir, model_name)

    # If model is not present locally, download & save it
    if not os.path.exists(model_path):
        logger.info(f"Model not found locally. Downloading model '{model_name}' with FP16...")
        
        # Download tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_name)

        # Download base model with optimizations
        base_model = AutoModel.from_pretrained(
            model_name,
            torch_dtype=torch.float16,
            low_cpu_mem_usage=True
        )

        # Wrap into SentenceTransformer
        model = SentenceTransformer(modules=[base_model])
        model.tokenizer = tokenizer

        # Save locally for future use
        os.makedirs(model_path, exist_ok=True)
        model.save(model_path)

        logger.info(f"Model saved at {model_path}")
    else:
        logger.info(f"Loading model from local path: {model_path}")
        model = SentenceTransformer(model_path)

    return model

model = load_model(settings.MODEL_NAME, settings.MODEL_DIR)

# ========================== Initialize ChromaDB Client & Collection ==========================

def init_chroma_client(chroma_path: str, collection_name: str):
    try:
        client = chromadb.PersistentClient(path=chroma_path)
        collection = client.get_or_create_collection(name=collection_name)
        logger.info(f"Connected to ChromaDB at {chroma_path}, using collection '{collection_name}'")
        return collection
    except Exception as e:
        logger.error(f"Failed to initialize ChromaDB: {e}")
        raise

collection = init_chroma_client(settings.CHROMA_DB_DIR, settings.COLLECTION_NAME)

# ========================== Embedding Utility Functions ==========================

def get_embeddings(text: str):
    try:
        embedding = model.encode([text])[0]
        logger.info(f"Generated embedding of shape {np.shape(embedding)} for text chunk.")
        return embedding
    except Exception as e:
        logger.error(f"Error generating embedding: {e}")
        raise

def split_into_chunks(text: str, chunk_size: int = 3):
    try:
        sentences = sent_tokenize(text)
        chunks = [" ".join(sentences[i:i+chunk_size]) for i in range(0, len(sentences), chunk_size)]
        logger.info(f"Split text into {len(chunks)} chunks (chunk size: {chunk_size})")
        return chunks
    except Exception as e:
        logger.error(f"Error splitting text into chunks: {e}")
        raise

def store_vector(doc_id: str, text: str, embedding):
    try:
        if not isinstance(embedding, np.ndarray):
            embedding = np.array(embedding)

        collection.add(
            documents=[text],
            embeddings=[embedding.tolist()],
            ids=[doc_id]
        )
        logger.info(f"Stored vector for doc ID: {doc_id}")
    except Exception as e:
        logger.error(f"Failed to store vector for doc ID {doc_id}: {e}")
        raise



def search_similar_chunks(query: str, top_k: int = 5):
    results = collection.query(query_texts=[query], n_results=top_k)
    return results.get("documents", [[]])[0]
