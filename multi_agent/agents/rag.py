"""Agente RAG — Nó do LangGraph.

Recupera contexto relevante do ChromaDB e gera resposta fundamentada
exclusivamente nos documentos disponíveis.
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from multi_agent.config import OPENAI_API_KEY, OPENAI_MODEL
from multi_agent.prompts.rag import RAG_SYSTEM_PROMPT
from multi_agent.rag.vectorstore import query_documents
from multi_agent.state import AgentState


def rag_node(state: AgentState) -> dict:
    """Nó RAG: recupera documentos e gera resposta fundamentada.

    Args:
        state: Estado atual do grafo com a pergunta do usuário.

    Returns:
        Dict com `context` (chunks recuperados) e `answer` (resposta final).
    """
    question = state["question"]

    # 1. Recuperar contexto do vector store
    docs = query_documents(question)

    if not docs:
        return {
            "context": "",
            "answer": (
                "📭 Não encontrei documentos relevantes na base de conhecimento "
                "para responder sua pergunta.\n\n"
                "**Dica:** Certifique-se de que os documentos foram ingeridos "
                "usando o comando `ingest <diretório>`."
            ),
        }

    # 2. Formatar contexto
    context_parts = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "Desconhecido")
        context_parts.append(f"[Documento {i} — Fonte: {source}]\n{doc.page_content}")
    context_text = "\n\n---\n\n".join(context_parts)

    # 3. Gerar resposta com contexto injetado
    llm = ChatOpenAI(
        model=OPENAI_MODEL,
        api_key=OPENAI_API_KEY,
        temperature=0.2,
    )

    system_prompt = RAG_SYSTEM_PROMPT.format(context=context_text)

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=question),
    ]

    response = llm.invoke(messages)

    return {
        "context": context_text,
        "answer": response.content,
    }
