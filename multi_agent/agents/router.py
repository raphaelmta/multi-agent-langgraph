"""Agente Router — Nó do LangGraph.

Decide se a pergunta do usuário necessita de contexto documental (RAG)
ou pode ser respondida diretamente pelo LLM.
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from multi_agent.config import OPENAI_API_KEY, OPENAI_MODEL
from multi_agent.prompts.router import ROUTER_SYSTEM_PROMPT
from multi_agent.state import AgentState


def router_node(state: AgentState) -> dict:
    """Nó router: decide a rota — 'rag' ou 'direct'.

    Args:
        state: Estado atual do grafo com a pergunta do usuário.

    Returns:
        Dict com `route` definido como "rag" ou "direct".
    """
    llm = ChatOpenAI(
        model=OPENAI_MODEL,
        api_key=OPENAI_API_KEY,
        temperature=0.0,
    )

    messages = [
        SystemMessage(content=ROUTER_SYSTEM_PROMPT),
        HumanMessage(content=state["question"]),
    ]

    response = llm.invoke(messages)
    result = response.content.strip().upper()

    if "NEEDS_CONTEXT" in result:
        return {"route": "rag"}

    return {"route": "direct"}
