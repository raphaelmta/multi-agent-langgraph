"""Agente de Resposta Direta — Nó do LangGraph.

Gera respostas para perguntas de conhecimento geral que não
necessitam de contexto documental.
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from multi_agent.config import OPENAI_API_KEY, OPENAI_MODEL
from multi_agent.prompts.direct import DIRECT_SYSTEM_PROMPT
from multi_agent.state import AgentState


def direct_node(state: AgentState) -> dict:
    """Nó de resposta direta: responde sem consultar documentos.

    Args:
        state: Estado atual do grafo com a pergunta do usuário.

    Returns:
        Dict com `answer` contendo a resposta gerada.
    """
    llm = ChatOpenAI(
        model=OPENAI_MODEL,
        api_key=OPENAI_API_KEY,
        temperature=0.3,
    )

    messages = [
        SystemMessage(content=DIRECT_SYSTEM_PROMPT),
        HumanMessage(content=state["question"]),
    ]

    response = llm.invoke(messages)

    return {
        "context": None,
        "answer": response.content,
    }
