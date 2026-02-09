"""Testes do grafo LangGraph (fluxo completo).

Testa o fluxo do grafo com mocks nos agentes para verificar
que as edges condicionais funcionam corretamente.
"""

from unittest.mock import patch, MagicMock


class TestGraphFlow:
    """Testes do fluxo do grafo multi-agente."""

    @patch("multi_agent.agents.direct.ChatOpenAI")
    @patch("multi_agent.agents.router.ChatOpenAI")
    @patch("multi_agent.agents.compliance.ChatOpenAI")
    def test_flow_allowed_direct(self, mock_compliance, mock_router, mock_direct):
        """Pergunta permitida com rota direta deve retornar resposta."""
        # Setup mocks
        mock_resp_allowed = MagicMock()
        mock_resp_allowed.content = "ALLOWED"
        mock_compliance.return_value.invoke.return_value = mock_resp_allowed

        mock_resp_direct = MagicMock()
        mock_resp_direct.content = "DIRECT"
        mock_router.return_value.invoke.return_value = mock_resp_direct

        mock_resp_answer = MagicMock()
        mock_resp_answer.content = "Paris é a capital da França."
        mock_direct.return_value.invoke.return_value = mock_resp_answer

        # Re-import to pick up mocks
        from multi_agent.graph import build_graph

        graph = build_graph()
        result = graph.invoke({"question": "Qual a capital da França?"})

        assert result["is_allowed"] is True
        assert result["route"] == "direct"
        assert result["answer"] == "Paris é a capital da França."

    @patch("multi_agent.agents.compliance.ChatOpenAI")
    def test_flow_blocked(self, mock_compliance):
        """Pergunta bloqueada deve encerrar sem prosseguir para router."""
        mock_resp = MagicMock()
        mock_resp.content = "BLOCKED|Tópico sobre política"
        mock_compliance.return_value.invoke.return_value = mock_resp

        from multi_agent.graph import build_graph

        graph = build_graph()
        result = graph.invoke({"question": "Quem devo votar?"})

        assert result["is_allowed"] is False
        assert "não posso responder" in result["answer"].lower()
        # Router não deve ter sido chamado
        assert result.get("route") is None

    @patch("multi_agent.agents.rag.query_documents")
    @patch("multi_agent.agents.rag.ChatOpenAI")
    @patch("multi_agent.agents.router.ChatOpenAI")
    @patch("multi_agent.agents.compliance.ChatOpenAI")
    def test_flow_allowed_rag(self, mock_compliance, mock_router, mock_rag_llm, mock_query):
        """Pergunta permitida com rota RAG deve buscar contexto e responder."""
        # Compliance: ALLOWED
        mock_resp_allowed = MagicMock()
        mock_resp_allowed.content = "ALLOWED"
        mock_compliance.return_value.invoke.return_value = mock_resp_allowed

        # Router: NEEDS_CONTEXT
        mock_resp_rag = MagicMock()
        mock_resp_rag.content = "NEEDS_CONTEXT"
        mock_router.return_value.invoke.return_value = mock_resp_rag

        # RAG: simular documentos encontrados
        from langchain_core.documents import Document

        mock_query.return_value = [
            Document(
                page_content="O horário de trabalho remoto é 09h às 18h.",
                metadata={"source": "politica.md"},
            )
        ]

        mock_resp_answer = MagicMock()
        mock_resp_answer.content = "Segundo a política, o horário é 09h às 18h."
        mock_rag_llm.return_value.invoke.return_value = mock_resp_answer

        from multi_agent.graph import build_graph

        graph = build_graph()
        result = graph.invoke(
            {"question": "Qual o horário do trabalho remoto?"}
        )

        assert result["is_allowed"] is True
        assert result["route"] == "rag"
        assert result["context"] is not None
        assert "09h" in result["answer"]
