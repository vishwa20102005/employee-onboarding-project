"""
document_processor.py
─────────────────────
Handles PDF ingestion:
  1. Read & extract text from uploaded PDFs (pypdf)
  2. Split text into overlapping chunks
  3. Generate embeddings (Azure OpenAI or mock)
  4. Upsert into FAISS vector store persisted on disk
"""

import os
import logging
from typing import List, Optional
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.schema import Document

from backend.config import settings
from rag.llm_factory import get_embeddings

logger = logging.getLogger(__name__)

VECTOR_DB_PATH = settings.VECTOR_DB_DIR
FAISS_INDEX_NAME = "onboarding_faiss_index"


def _get_or_create_vectorstore(embeddings) -> Optional[FAISS]:
    """Load existing FAISS index or return None if it does not exist."""
    index_path = os.path.join(VECTOR_DB_PATH, FAISS_INDEX_NAME)
    if os.path.exists(index_path):
        try:
            vs = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
            logger.info("Loaded existing FAISS index.")
            return vs
        except Exception as e:
            logger.warning(f"Could not load FAISS index: {e}. Creating fresh index.")
    return None


def process_and_index_pdf(file_path: str, file_name: str) -> dict:
    """
    Load a PDF, chunk it, embed it, and upsert into the FAISS vector store.
    Returns a summary dict with chunk count.
    """
    logger.info(f"Processing PDF: {file_name}")

    # Load
    loader = PyPDFLoader(file_path)
    raw_pages: List[Document] = loader.load()

    # Split
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks: List[Document] = splitter.split_documents(raw_pages)

    # Metadata
    for chunk in chunks:
        chunk.metadata["source"] = file_name

    logger.info(f"Split into {len(chunks)} chunks.")

    if not chunks:
        return {"status": "no_content", "chunks": 0}

    # Embed + index
    embeddings = get_embeddings()
    index_path = os.path.join(VECTOR_DB_PATH, FAISS_INDEX_NAME)
    existing_vs = _get_or_create_vectorstore(embeddings)

    if existing_vs:
        existing_vs.add_documents(chunks)
        existing_vs.save_local(index_path)
    else:
        new_vs = FAISS.from_documents(chunks, embeddings)
        new_vs.save_local(index_path)

    logger.info(f"FAISS index saved to {index_path}")
    return {"status": "success", "chunks": len(chunks), "file": file_name}


def similarity_search(query: str, k: int = 5) -> List[Document]:
    """Retrieve top-k relevant chunks for a query."""
    embeddings = get_embeddings()
    index_path = os.path.join(VECTOR_DB_PATH, FAISS_INDEX_NAME)

    if not os.path.exists(index_path):
        logger.warning("No FAISS index found. Returning empty results.")
        return []

    vs = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
    results = vs.similarity_search(query, k=k)
    return results
