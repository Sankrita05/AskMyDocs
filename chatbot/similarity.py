import torch
from sentence_transformers import util
from upload.embedding_utils import get_embeddings

def is_query_relevant_to_chunks(query: str, chunks: list[str], threshold: float = 0.3) -> bool:
    if not chunks:
        return False
    query_embedding = torch.tensor(get_embeddings(query))
    chunk_embeddings = [torch.tensor(get_embeddings(chunk)) for chunk in chunks]
    cosine_scores = util.cos_sim(query_embedding, torch.stack(chunk_embeddings))
    return float(cosine_scores.max()) >= threshold

def is_relevant(chunk: str, answer: str, threshold: int = 5) -> bool:
    chunk_words = set(chunk.lower().split())
    answer_words = set(answer.lower().split())
    return len(chunk_words & answer_words) >= threshold
