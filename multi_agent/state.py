"""Estado compartilhado do grafo LangGraph.

Define o TypedDict que flui entre todos os nós do grafo,
garantindo tipagem forte e rastreabilidade do fluxo.
"""

from typing import TypedDict, Optional


class AgentState(TypedDict):
    """Estado que percorre todos os nós do grafo multi-agente.

    Attributes:
        question: Pergunta original do usuário.
        is_allowed: Resultado da verificação de compliance (True = permitido).
        compliance_message: Mensagem de bloqueio quando a pergunta é sensível.
        route: Decisão do router — "rag" ou "direct".
        context: Chunks de documentos recuperados pelo RAG.
        answer: Resposta final gerada pelo sistema.
    """

    question: str
    is_allowed: Optional[bool]
    compliance_message: Optional[str]
    route: Optional[str]
    context: Optional[str]
    answer: Optional[str]
