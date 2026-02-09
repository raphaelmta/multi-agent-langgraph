"""Carregador de documentos para o pipeline RAG.

Suporta arquivos .txt, .md e .pdf.
Carrega todos os documentos de um diretório, preservando metadados de origem.
"""

import os
from typing import List

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    TextLoader,
    UnstructuredMarkdownLoader,
    PyPDFLoader,
)


# Mapeamento de extensão → loader
_LOADERS = {
    ".txt": TextLoader,
    ".md": UnstructuredMarkdownLoader,
    ".pdf": PyPDFLoader,
}

SUPPORTED_EXTENSIONS = set(_LOADERS.keys())


def load_documents(directory: str) -> List[Document]:
    """Carrega todos os documentos suportados de um diretório.

    Args:
        directory: Caminho do diretório contendo os documentos.

    Returns:
        Lista de Documents do LangChain com metadados de origem.

    Raises:
        FileNotFoundError: Se o diretório não existir.
    """
    if not os.path.isdir(directory):
        raise FileNotFoundError(f"Diretório não encontrado: {directory}")

    documents: List[Document] = []

    for root, _, files in os.walk(directory):
        for filename in sorted(files):
            ext = os.path.splitext(filename)[1].lower()
            if ext not in _LOADERS:
                continue

            filepath = os.path.join(root, filename)
            loader_class = _LOADERS[ext]

            try:
                loader = loader_class(filepath)
                docs = loader.load()
                # Garantir que cada documento tenha a fonte nos metadados
                for doc in docs:
                    doc.metadata["source"] = filename
                documents.extend(docs)
                print(f"  ✅ {filename} ({len(docs)} página(s))")
            except Exception as e:
                print(f"  ❌ Erro ao carregar {filename}: {e}")

    return documents
