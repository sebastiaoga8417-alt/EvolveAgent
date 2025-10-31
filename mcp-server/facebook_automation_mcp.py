#!/usr/bin/env python3
"""
MCP Server para Facebook Business Automation
Permite controlar automação do Facebook via protocolo MCP
"""

import asyncio
import json
import logging
from typing import Any, Dict, List
import httpx
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("facebook-automation-mcp")

# URL do servidor de automação
API_BASE_URL = "http://localhost:8888/api/v1/facebook-automation"


class FacebookAutomationMCP:
    """
    MCP Server para controlar automação do Facebook Business Manager
    """

    def __init__(self):
        self.server = Server("facebook-automation")
        self.http_client = httpx.AsyncClient(timeout=30.0)
        self.setup_handlers()

    def setup_handlers(self):
        """
        Configura os handlers do MCP
        """

        @self.server.list_tools()
        async def handle_list_tools() -> list[Tool]:
            """
            Lista todas as ferramentas disponíveis
            """
            return [
                Tool(
                    name="list_sessions",
                    description="Lista todas as sessões ativas do Tampermonkey conectadas",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                    },
                ),
                Tool(
                    name="create_ads_bulk",
                    description="Cria múltiplos anúncios no Facebook Business Manager de uma vez",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "sessionId": {
                                "type": "string",
                                "description": "ID da sessão ativa do Tampermonkey"
                            },
                            "ads": {
                                "type": "array",
                                "description": "Lista de anúncios a serem criados",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "campaignName": {"type": "string"},
                                        "adSetName": {"type": "string"},
                                        "adName": {"type": "string"},
                                        "objective": {"type": "string"},
                                        "budget": {"type": "number"},
                                        "targeting": {"type": "object"},
                                        "creative": {
                                            "type": "object",
                                            "properties": {
                                                "primaryText": {"type": "string"},
                                                "headline": {"type": "string"},
                                                "description": {"type": "string"}
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        "required": ["sessionId", "ads"]
                    },
                ),
                Tool(
                    name="edit_ads_bulk",
                    description="Edita múltiplos anúncios ao mesmo tempo",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "sessionId": {"type": "string"},
                            "adIds": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "IDs dos anúncios a serem editados"
                            },
                            "updates": {
                                "type": "object",
                                "description": "Atualizações a serem aplicadas",
                                "properties": {
                                    "status": {"type": "string"},
                                    "budget": {"type": "number"}
                                }
                            }
                        },
                        "required": ["sessionId", "adIds", "updates"]
                    },
                ),
                Tool(
                    name="adjust_budget_percentage",
                    description="Ajusta o orçamento de múltiplos anúncios por porcentagem (aumentar ou diminuir)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "sessionId": {"type": "string"},
                            "adIds": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "percentage": {
                                "type": "number",
                                "description": "Porcentagem de ajuste (ex: 10 para 10%)"
                            },
                            "operation": {
                                "type": "string",
                                "enum": ["increase", "decrease"],
                                "description": "Aumentar ou diminuir o orçamento"
                            }
                        },
                        "required": ["sessionId", "adIds", "percentage", "operation"]
                    },
                ),
                Tool(
                    name="get_session_status",
                    description="Obtém o status de uma sessão específica",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "sessionId": {"type": "string"}
                        },
                        "required": ["sessionId"]
                    },
                ),
                Tool(
                    name="get_command_result",
                    description="Obtém o resultado de um comando executado",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "commandId": {"type": "string"}
                        },
                        "required": ["commandId"]
                    },
                ),
                Tool(
                    name="test_automation",
                    description="Testa se a automação está funcionando corretamente",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "sessionId": {"type": "string"}
                        },
                        "required": ["sessionId"]
                    },
                ),
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
            """
            Executa uma ferramenta
            """
            try:
                if name == "list_sessions":
                    result = await self.list_sessions()
                elif name == "create_ads_bulk":
                    result = await self.create_ads_bulk(arguments)
                elif name == "edit_ads_bulk":
                    result = await self.edit_ads_bulk(arguments)
                elif name == "adjust_budget_percentage":
                    result = await self.adjust_budget_percentage(arguments)
                elif name == "get_session_status":
                    result = await self.get_session_status(arguments)
                elif name == "get_command_result":
                    result = await self.get_command_result(arguments)
                elif name == "test_automation":
                    result = await self.test_automation(arguments)
                else:
                    raise ValueError(f"Ferramenta desconhecida: {name}")

                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            except Exception as e:
                logger.error(f"Erro ao executar ferramenta {name}: {str(e)}")
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": False,
                        "error": str(e)
                    }, indent=2)
                )]

    # ============================================
    # MÉTODOS DE API
    # ============================================

    async def list_sessions(self) -> Dict:
        """Lista sessões ativas"""
        response = await self.http_client.get(f"{API_BASE_URL}/sessions")
        return response.json()

    async def create_ads_bulk(self, args: Dict) -> Dict:
        """Cria anúncios em massa"""
        response = await self.http_client.post(
            f"{API_BASE_URL}/create-ads",
            json=args
        )
        return response.json()

    async def edit_ads_bulk(self, args: Dict) -> Dict:
        """Edita anúncios em massa"""
        response = await self.http_client.post(
            f"{API_BASE_URL}/edit-ads",
            json=args
        )
        return response.json()

    async def adjust_budget_percentage(self, args: Dict) -> Dict:
        """Ajusta orçamento por porcentagem"""
        response = await self.http_client.post(
            f"{API_BASE_URL}/adjust-budget",
            json=args
        )
        return response.json()

    async def get_session_status(self, args: Dict) -> Dict:
        """Obtém status da sessão"""
        session_id = args["sessionId"]
        response = await self.http_client.get(
            f"{API_BASE_URL}/sessions/{session_id}/status"
        )
        return response.json()

    async def get_command_result(self, args: Dict) -> Dict:
        """Obtém resultado de comando"""
        command_id = args["commandId"]
        response = await self.http_client.get(
            f"{API_BASE_URL}/commands/{command_id}/result"
        )
        return response.json()

    async def test_automation(self, args: Dict) -> Dict:
        """Testa automação"""
        response = await self.http_client.post(
            f"{API_BASE_URL}/test-automation",
            params={"sessionId": args["sessionId"]}
        )
        return response.json()

    async def run(self):
        """
        Inicia o servidor MCP
        """
        async with stdio_server() as (read_stream, write_stream):
            logger.info("Facebook Automation MCP Server iniciado")
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="facebook-automation",
                    server_version="1.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={},
                    ),
                ),
            )


async def main():
    """Função principal"""
    mcp = FacebookAutomationMCP()
    await mcp.run()


if __name__ == "__main__":
    asyncio.run(main())
