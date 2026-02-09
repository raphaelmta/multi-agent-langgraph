"""Vector Store — ChromaDB para armazenamento e recuperação de embeddings.

Gerencia a coleção ChromaDB: ingestão de documentos (com embeddings via OpenAI)
e busca por similaridade.
"""

from typing import List, Optional

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from multi_agent.config import (
    OPENAI_API_KEY,
    CHROMA_PERSIST_DIR,
    CHROMA_COLLECTION,
    RETRIEVER_K,
)


def _get_embeddings() -> OpenAIEmbeddings:
    """Retorna a instância de embeddings OpenAI."""
    return OpenAIEmbeddings(
        api_key=OPENAI_API_KEY,
        model="text-embedding-3-small",
    )


def _get_vectorstore() -> Chroma:
    """Retorna a instância do ChromaDB com persistência."""
    return Chroma(
        collection_name=CHROMA_COLLECTION,
        embedding_function=_get_embeddings(),
        persist_directory=CHROMA_PERSIST_DIR,
    )


def ingest_documents(chunks: List[Document]) -> int:
    """Ingere chunks no ChromaDB, gerando embeddings automaticamente.

    Args:
        chunks: Lista de Documents (chunks) a serem armazenados.

    Returns:
        Quantidade de chunks ingeridos.
    """
    if not chunks:
        return 0

    vectorstore = _get_vectorstore()
    vectorstore.add_documents(chunks)
    return len(chunks)


def query_documents(question: str, k: Optional[int] = None) -> List[Document]:
    """Busca documentos relevantes por similaridade no ChromaDB.

    Args:
        question: Pergunta do usuário para busca semântica.
        k: Número de documentos a retornar (default: RETRIEVER_K da config).

    Returns:
        Lista dos k documentos mais relevantes.
    """
    if k is None:
        k = RETRIEVER_K

    vectorstore = _get_vectorstore()

    try:
        results = vectorstore.similarity_search(question, k=k)
    except Exception:
        # Collection pode não existir ainda
        return []

    return results


def get_collection_stats() -> dict:
    """Retorna estatísticas da coleção ChromaDB.

    Returns:
        Dict com `total_documents` e `collection_name`.
    """
    try:
        vectorstore = _get_vectorstore()
        collection = vectorstore._collection
        count = collection.count()
        return {
            "collection_name": CHROMA_COLLECTION,
            "total_documents": count,
        }
    except Exception:
        return {
            "collection_name": CHROMA_COLLECTION,
            "total_documents": 0,
        }
