"""Testes do agente Router.

Usa mocks para testar o parsing da decisão de roteamento.
"""

from unittest.mock import patch, MagicMock

from multi_agent.agents.router import router_node


def _mock_llm_response(content: str):
    """Cria mock que simula resposta do ChatOpenAI."""
    mock_response = MagicMock()
    mock_response.content = content
    return mock_response


class TestRouterNode:
    """Testes do nó de roteamento."""

    @patch("multi_agent.agents.router.ChatOpenAI")
    def test_route_to_rag(self, mock_chat):
        """Pergunta sobre documentos deve rotear para RAG."""
        mock_chat.return_value.invoke.return_value = _mock_llm_response("NEEDS_CONTEXT")

        state = {"question": "O que diz a política de trabalho remoto?"}
        result = router_node(state)

        assert result["route"] == "rag"

    @patch("multi_agent.agents.router.ChatOpenAI")
    def test_route_to_direct(self, mock_chat):
        """Pergunta genérica deve rotear para resposta direta."""
        mock_chat.return_value.invoke.return_value = _mock_llm_response("DIRECT")

        state = {"question": "Qual a capital da França?"}
        result = router_node(state)

        assert result["route"] == "direct"

    @patch("multi_agent.agents.router.ChatOpenAI")
    def test_default_route_is_direct(self, mock_chat):
        """Resposta inesperada deve rotear para direto (fallback seguro)."""
        mock_chat.return_value.invoke.return_value = _mock_llm_response("UNKNOWN_RESPONSE")

        state = {"question": "Olá, bom dia!"}
        result = router_node(state)

        assert result["route"] == "direct"
