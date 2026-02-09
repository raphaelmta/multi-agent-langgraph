"""Agente de Compliance — Nó do LangGraph.

Verifica se a pergunta do usuário aborda tópicos sensíveis/proibidos.
Se bloqueada, define `is_allowed=False` e gera mensagem de bloqueio amigável.
Se permitida, define `is_allowed=True` para que o fluxo continue.
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from multi_agent.config import OPENAI_API_KEY, OPENAI_MODEL
from multi_agent.prompts.compliance import COMPLIANCE_SYSTEM_PROMPT
from multi_agent.state import AgentState


def compliance_node(state: AgentState) -> dict:
    """Nó de compliance: classifica a pergunta como ALLOWED ou BLOCKED.

    Args:
        state: Estado atual do grafo com a pergunta do usuário.

    Returns:
        Dict com `is_allowed` e opcionalmente `compliance_message` e `answer`.
    """
    llm = ChatOpenAI(
        model=OPENAI_MODEL,
        api_key=OPENAI_API_KEY,
        temperature=0.0,
    )

    messages = [
        SystemMessage(content=COMPLIANCE_SYSTEM_PROMPT),
        HumanMessage(content=state["question"]),
    ]

    response = llm.invoke(messages)
    result = response.content.strip()

    if result.startswith("BLOCKED"):
        parts = result.split("|", 1)
        reason = parts[1].strip() if len(parts) > 1 else "Conteúdo não permitido."
        return {
            "is_allowed": False,
            "compliance_message": reason,
            "answer": (
                f"⚠️ **Pergunta não permitida**\n\n"
                f"Desculpe, não posso responder a essa pergunta.\n"
                f"**Motivo:** {reason}\n\n"
                f"Se você tiver outras perguntas sobre temas permitidos, "
                f"ficarei feliz em ajudar!"
            ),
        }

    return {
        "is_allowed": True,
        "compliance_message": None,
    }
