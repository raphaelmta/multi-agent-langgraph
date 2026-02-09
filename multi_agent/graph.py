"""Grafo LangGraph — Orquestração do fluxo multi-agente.

Define o StateGraph com os nós:
  1. compliance → verifica se a pergunta é permitida
  2. router    → decide se usa RAG ou resposta direta
  3. rag       → busca contexto e gera resposta fundamentada
  4. direct    → gera resposta sem contexto documental

Edges condicionais controlam o fluxo:
  - compliance → BLOCKED → END (resposta de bloqueio já definida)
  - compliance → ALLOWED → router
  - router → "rag" → rag → END
  - router → "direct" → direct → END
"""

from langgraph.graph import StateGraph, END

from multi_agent.state import AgentState
from multi_agent.agents.compliance import compliance_node
from multi_agent.agents.router import router_node
from multi_agent.agents.rag import rag_node
from multi_agent.agents.direct import direct_node


def _compliance_edge(state: AgentState) -> str:
    """Edge condicional após compliance: se bloqueado, encerra."""
    if state.get("is_allowed") is False:
        return "blocked"
    return "allowed"


def _router_edge(state: AgentState) -> str:
    """Edge condicional após router: RAG ou direto."""
    return state.get("route", "direct")


def build_graph() -> StateGraph:
    """Constrói e compila o grafo multi-agente.

    Returns:
        Grafo compilado pronto para `invoke()`.
    """
    graph = StateGraph(AgentState)

    # ── Adicionar nós ──────────────────────────────────────
    graph.add_node("compliance", compliance_node)
    graph.add_node("router", router_node)
    graph.add_node("rag", rag_node)
    graph.add_node("direct", direct_node)

    # ── Definir ponto de entrada ───────────────────────────
    graph.set_entry_point("compliance")

    # ── Edges condicionais ─────────────────────────────────
    graph.add_conditional_edges(
        "compliance",
        _compliance_edge,
        {
            "blocked": END,
            "allowed": "router",
        },
    )

    graph.add_conditional_edges(
        "router",
        _router_edge,
        {
            "rag": "rag",
            "direct": "direct",
        },
    )

    # ── Edges finais ───────────────────────────────────────
    graph.add_edge("rag", END)
    graph.add_edge("direct", END)

    return graph.compile()


# Instância global do grafo compilado
app = build_graph()
