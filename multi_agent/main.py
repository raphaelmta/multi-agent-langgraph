"""CLI interativo do sistema multi-agente.

Uso:
    python -m multi_agent.main

Comandos especiais:
    ingest <diretório>  — Carrega documentos no vector store
    stats               — Mostra estatísticas do vector store
    exit / quit / sair  — Encerra o programa
"""

import sys

from multi_agent.graph import app
from multi_agent.rag.loader import load_documents
from multi_agent.rag.chunker import chunk_documents
from multi_agent.rag.vectorstore import ingest_documents, get_collection_stats


BANNER = """
╔══════════════════════════════════════════════════════════════╗
║          🤖  Assistente Inteligente Multi-Agente            ║
║                                                              ║
║  Faça perguntas livremente. O sistema irá:                   ║
║  • Verificar compliance automaticamente                      ║
║  • Buscar em documentos quando necessário (RAG)              ║
║  • Responder com base em fontes confiáveis                   ║
║                                                              ║
║  Comandos: ingest <dir> | stats | exit                       ║
╚══════════════════════════════════════════════════════════════╝
"""


def handle_ingest(args: str) -> None:
    """Executa o pipeline de ingestão de documentos."""
    directory = args.strip()
    if not directory:
        print("❌ Uso: ingest <diretório>")
        print("   Exemplo: ingest ./docs")
        return

    print(f"\n📂 Carregando documentos de: {directory}")
    try:
        docs = load_documents(directory)
    except FileNotFoundError as e:
        print(f"❌ {e}")
        return

    if not docs:
        print("⚠️  Nenhum documento suportado encontrado (.txt, .md, .pdf)")
        return

    print(f"\n✂️  Dividindo em chunks...")
    chunks = chunk_documents(docs)
    print(f"   {len(chunks)} chunks gerados a partir de {len(docs)} documento(s)")

    print(f"\n📦 Ingerindo no ChromaDB...")
    count = ingest_documents(chunks)
    print(f"   ✅ {count} chunks armazenados com sucesso!\n")


def handle_stats() -> None:
    """Mostra estatísticas do vector store."""
    stats = get_collection_stats()
    print(f"\n📊 Vector Store Stats:")
    print(f"   Coleção: {stats['collection_name']}")
    print(f"   Total de chunks: {stats['total_documents']}\n")


def handle_question(question: str) -> None:
    """Processa uma pergunta pelo grafo multi-agente."""
    result = app.invoke({"question": question})
    answer = result.get("answer", "Erro: nenhuma resposta gerada.")
    print(f"\n{answer}\n")


def main() -> None:
    """Loop principal do CLI interativo."""
    print(BANNER)

    while True:
        try:
            user_input = input("📝 Você: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 Até logo!")
            sys.exit(0)

        if not user_input:
            continue

        # Comandos especiais
        lower = user_input.lower()

        if lower in ("exit", "quit", "sair"):
            print("\n👋 Até logo!")
            break

        if lower == "stats":
            handle_stats()
            continue

        if lower.startswith("ingest "):
            handle_ingest(user_input[7:])
            continue

        if lower == "ingest":
            print("❌ Uso: ingest <diretório>")
            continue

        # Processar pergunta
        handle_question(user_input)


if __name__ == "__main__":
    main()
