"""
Embeddings client for semantic search.
Uses sentence-transformers for text embeddings.
"""

from typing import List, Dict
from loguru import logger
import json


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, any]]:
    """
    Split text into overlapping chunks for RAG indexing.
    
    Args:
        text: Text to chunk
        chunk_size: Size of each chunk in characters
        overlap: Overlap between chunks
        
    Returns:
        List of chunks with metadata
    """
    try:
        chunks = []
        start = 0
        index = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_content = text[start:end]
            
            chunks.append({
                "chunk_index": index,
                "content": chunk_content,
                "start_char": start,
                "end_char": end
            })
            
            start += (chunk_size - overlap)
            index += 1
        
        logger.info(f"Split text into {len(chunks)} chunks")
        return chunks
        
    except Exception as e:
        logger.error(f"Failed to chunk text: {e}")
        return []


async def generate_embeddings(text_chunks: List[str]) -> List[List[float]]:
    """
    Generate embeddings for text chunks using sentence-transformers.

    Args:
        text_chunks: List of text chunks

    Returns:
        List of embedding vectors (384-dim)
    """
    try:
        logger.info(f"Generating embeddings for {len(text_chunks)} chunks")

        # Import sentence-transformers
        try:
            from sentence_transformers import SentenceTransformer

            # Load lightweight model (384-dimensional embeddings)
            model = SentenceTransformer('all-MiniLM-L6-v2')

            # Generate embeddings
            embeddings = model.encode(text_chunks, show_progress_bar=False)

            # Convert to list format
            embeddings_list = embeddings.tolist()

            logger.success(f"Generated {len(embeddings_list)} embeddings")
            return embeddings_list

        except ImportError:
            logger.warning("sentence-transformers not available - returning mock embeddings")
            # Fallback to mock embeddings if library not installed
            mock_embeddings = [[0.1] * 384 for _ in text_chunks]
            return mock_embeddings

    except Exception as e:
        logger.error(f"Failed to generate embeddings: {e}")
        return []


def save_embeddings_to_json(chunks_with_embeddings: List[Dict], output_path: str) -> bool:
    """
    Save chunks and embeddings to JSON file for RAG indexing.
    
    Args:
        chunks_with_embeddings: List of chunks with embedding vectors
        output_path: Path to save JSON file
        
    Returns:
        True if successful, False otherwise
    """
    try:
        with open(output_path, 'w') as f:
            json.dump(chunks_with_embeddings, f)
        
        logger.success(f"Saved embeddings to {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to save embeddings: {e}")
        return False

