"""Testes do pipeline RAG (loader, chunker).

Testa o carregamento e chunking de documentos sem depender de API key.
"""

import os
import tempfile

from multi_agent.rag.loader import load_documents
from multi_agent.rag.chunker import chunk_documents


class TestLoader:
    """Testes do carregador de documentos."""

    def test_load_txt_file(self):
        """Deve carregar arquivos .txt."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.txt")
            with open(filepath, "w") as f:
                f.write("Este é um documento de teste para o RAG.")

            docs = load_documents(tmpdir)
            assert len(docs) == 1
            assert "teste" in docs[0].page_content.lower()
            assert docs[0].metadata["source"] == "test.txt"

    def test_load_md_file(self):
        """Deve carregar arquivos .md."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.md")
            with open(filepath, "w") as f:
                f.write("# Título\n\nConteúdo do documento markdown.")

            docs = load_documents(tmpdir)
            assert len(docs) >= 1
            assert docs[0].metadata["source"] == "test.md"

    def test_load_empty_directory(self):
        """Diretório vazio deve retornar lista vazia."""
        with tempfile.TemporaryDirectory() as tmpdir:
            docs = load_documents(tmpdir)
            assert docs == []

    def test_load_unsupported_files(self):
        """Arquivos não suportados devem ser ignorados."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "image.png")
            with open(filepath, "w") as f:
                f.write("not a real image")

            docs = load_documents(tmpdir)
            assert docs == []

    def test_directory_not_found(self):
        """Diretório inexistente deve lançar FileNotFoundError."""
        try:
            load_documents("/caminho/que/nao/existe")
            assert False, "Deveria lançar FileNotFoundError"
        except FileNotFoundError:
            pass


class TestChunker:
    """Testes do chunker."""

    def test_chunk_small_document(self):
        """Documento pequeno deve gerar 1 chunk."""
        from langchain_core.documents import Document

        docs = [Document(page_content="Texto curto.", metadata={"source": "test.txt"})]
        chunks = chunk_documents(docs)
        assert len(chunks) == 1
        assert chunks[0].metadata["source"] == "test.txt"

    def test_chunk_large_document(self):
        """Documento grande deve gerar múltiplos chunks."""
        from langchain_core.documents import Document

        # Criar documento com ~3000 caracteres (deve gerar ~3+ chunks com chunk_size=1000)
        content = "Este é um parágrafo de teste. " * 150  # ~4500 chars
        docs = [Document(page_content=content, metadata={"source": "large.txt"})]
        chunks = chunk_documents(docs)
        assert len(chunks) > 1
        # Verificar que metadados são preservados
        for chunk in chunks:
            assert chunk.metadata["source"] == "large.txt"
