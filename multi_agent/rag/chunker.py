"""Chunker — divisão de documentos em chunks para o pipeline RAG.

Usa RecursiveCharacterTextSplitter do LangChain para dividir documentos
em chunks menores com sobreposição, preservando metadados.
"""

from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from multi_agent.config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_documents(documents: List[Document]) -> List[Document]:
    """Divide documentos em chunks menores com sobreposição.

    Args:
        documents: Lista de Documents carregados pelo loader.

    Returns:
        Lista de Documents menores (chunks) com metadados preservados.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = splitter.split_documents(documents)
    return chunks
