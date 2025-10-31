#!/usr/bin/env python3
"""
Cliente Python para controlar automação do Facebook Business Manager
"""

import requests
import time
import json
from typing import List, Dict, Optional


class FacebookAutomationClient:
    """
    Cliente para interagir com a API de automação do Facebook
    """

    def __init__(self, base_url: str = "http://localhost:8888/api/v1/facebook-automation"):
        self.base_url = base_url
        self.session = requests.Session()

    def list_sessions(self) -> Dict:
        """
        Lista todas as sessões ativas
        """
        response = self.session.get(f"{self.base_url}/sessions")
        response.raise_for_status()
        return response.json()

    def get_active_session_id(self) -> Optional[str]:
        """
        Retorna o ID da primeira sessão ativa encontrada
        """
        sessions_data = self.list_sessions()
        sessions = sessions_data.get("sessions", [])

        if sessions:
            return sessions[0]["id"]

        return None

    def create_ads_bulk(self, session_id: str, ads_data: List[Dict]) -> Dict:
        """
        Cria anúncios em massa

        Args:
            session_id: ID da sessão ativa
            ads_data: Lista de dicionários com dados dos anúncios

        Returns:
            Resposta da API com commandId

        Example:
            ads = [
                {
                    "campaignName": "Campanha Verão 2024",
                    "adSetName": "Conjunto 1",
                    "adName": "Anúncio Praia 1",
                    "objective": "REACH",
                    "budget": 50.00,
                    "creative": {
                        "primaryText": "Aproveite o verão!",
                        "headline": "Ofertas Imperdíveis",
                        "description": "Até 50% OFF"
                    }
                }
            ]
            result = client.create_ads_bulk(session_id, ads)
        """
        payload = {
            "sessionId": session_id,
            "ads": ads_data
        }

        response = self.session.post(
            f"{self.base_url}/create-ads",
            json=payload
        )
        response.raise_for_status()
        return response.json()

    def edit_ads_bulk(self, session_id: str, ad_ids: List[str], updates: Dict) -> Dict:
        """
        Edita anúncios em massa

        Args:
            session_id: ID da sessão
            ad_ids: Lista de IDs dos anúncios
            updates: Dicionário com atualizações

        Example:
            updates = {
                "status": "PAUSED",
                "budget": 75.00
            }
            result = client.edit_ads_bulk(session_id, ["123", "456"], updates)
        """
        payload = {
            "sessionId": session_id,
            "adIds": ad_ids,
            "updates": updates
        }

        response = self.session.post(
            f"{self.base_url}/edit-ads",
            json=payload
        )
        response.raise_for_status()
        return response.json()

    def adjust_budget_percentage(
        self,
        session_id: str,
        ad_ids: List[str],
        percentage: float,
        operation: str = "increase"
    ) -> Dict:
        """
        Ajusta orçamento por porcentagem

        Args:
            session_id: ID da sessão
            ad_ids: Lista de IDs dos anúncios
            percentage: Porcentagem de ajuste (ex: 10 para 10%)
            operation: "increase" ou "decrease"

        Example:
            # Aumenta em 20%
            result = client.adjust_budget_percentage(
                session_id,
                ["123", "456"],
                20,
                "increase"
            )
        """
        payload = {
            "sessionId": session_id,
            "adIds": ad_ids,
            "percentage": percentage,
            "operation": operation
        }

        response = self.session.post(
            f"{self.base_url}/adjust-budget",
            json=payload
        )
        response.raise_for_status()
        return response.json()

    def get_session_status(self, session_id: str) -> Dict:
        """
        Obtém status de uma sessão
        """
        response = self.session.get(
            f"{self.base_url}/sessions/{session_id}/status"
        )
        response.raise_for_status()
        return response.json()

    def get_command_result(self, command_id: str) -> Dict:
        """
        Obtém o resultado de um comando

        Pode ser necessário esperar alguns segundos até o comando ser executado
        """
        response = self.session.get(
            f"{self.base_url}/commands/{command_id}/result"
        )
        response.raise_for_status()
        return response.json()

    def wait_for_command_result(
        self,
        command_id: str,
        max_wait: int = 60,
        poll_interval: int = 2
    ) -> Dict:
        """
        Aguarda o resultado de um comando

        Args:
            command_id: ID do comando
            max_wait: Tempo máximo de espera em segundos
            poll_interval: Intervalo entre verificações em segundos

        Returns:
            Resultado do comando
        """
        elapsed = 0

        while elapsed < max_wait:
            result = self.get_command_result(command_id)

            if result.get("success"):
                return result

            time.sleep(poll_interval)
            elapsed += poll_interval

        raise TimeoutError(f"Comando {command_id} não completou em {max_wait}s")

    def test_automation(self, session_id: str) -> Dict:
        """
        Testa se a automação está funcionando
        """
        response = self.session.post(
            f"{self.base_url}/test-automation",
            params={"sessionId": session_id}
        )
        response.raise_for_status()
        return response.json()


# ============================================
# EXEMPLOS DE USO
# ============================================

def example_create_ads():
    """
    Exemplo: Criar anúncios em massa
    """
    client = FacebookAutomationClient()

    # Obtém sessão ativa
    session_id = client.get_active_session_id()
    if not session_id:
        print("Nenhuma sessão ativa encontrada!")
        print("Abra o Facebook Business Manager com o Tampermonkey ativo.")
        return

    print(f"Usando sessão: {session_id}")

    # Define os anúncios a serem criados
    ads = [
        {
            "campaignName": "Black Friday 2024",
            "adSetName": "Conjunto Eletrônicos",
            "adName": "Anúncio Notebook 1",
            "objective": "CONVERSIONS",
            "budget": 100.00,
            "creative": {
                "primaryText": "Notebooks com até 40% OFF na Black Friday!",
                "headline": "Ofertas Especiais",
                "description": "Promoções válidas por tempo limitado"
            }
        },
        {
            "campaignName": "Black Friday 2024",
            "adSetName": "Conjunto Smartphones",
            "adName": "Anúncio Celular 1",
            "objective": "CONVERSIONS",
            "budget": 150.00,
            "creative": {
                "primaryText": "Smartphones em promoção! Não perca!",
                "headline": "Black Friday",
                "description": "Os melhores preços do ano"
            }
        },
    ]

    # Envia comando
    result = client.create_ads_bulk(session_id, ads)
    print(f"Comando enviado: {json.dumps(result, indent=2)}")

    # Aguarda resultado
    command_id = result.get("commandId")
    if command_id:
        print(f"\nAguardando execução do comando {command_id}...")
        try:
            final_result = client.wait_for_command_result(command_id, max_wait=120)
            print(f"Resultado: {json.dumps(final_result, indent=2)}")
        except TimeoutError as e:
            print(f"Timeout: {e}")


def example_adjust_budget():
    """
    Exemplo: Ajustar orçamento em massa
    """
    client = FacebookAutomationClient()

    session_id = client.get_active_session_id()
    if not session_id:
        print("Nenhuma sessão ativa!")
        return

    # IDs dos anúncios que você quer ajustar
    # (você pode obter esses IDs através do Facebook ou de outro comando)
    ad_ids = ["12345", "67890", "11111"]

    # Aumenta o orçamento em 25%
    result = client.adjust_budget_percentage(
        session_id=session_id,
        ad_ids=ad_ids,
        percentage=25,
        operation="increase"
    )

    print(f"Comando enviado: {json.dumps(result, indent=2)}")

    # Aguarda resultado
    command_id = result.get("commandId")
    if command_id:
        try:
            final_result = client.wait_for_command_result(command_id)
            print(f"Resultado: {json.dumps(final_result, indent=2)}")
        except TimeoutError as e:
            print(f"Timeout: {e}")


def example_edit_ads():
    """
    Exemplo: Editar anúncios em massa
    """
    client = FacebookAutomationClient()

    session_id = client.get_active_session_id()
    if not session_id:
        print("Nenhuma sessão ativa!")
        return

    ad_ids = ["12345", "67890"]

    # Pausa os anúncios
    updates = {
        "status": "PAUSED"
    }

    result = client.edit_ads_bulk(session_id, ad_ids, updates)
    print(f"Comando enviado: {json.dumps(result, indent=2)}")


def example_list_sessions():
    """
    Exemplo: Listar sessões ativas
    """
    client = FacebookAutomationClient()

    sessions_data = client.list_sessions()
    print(f"Sessões ativas: {json.dumps(sessions_data, indent=2)}")


if __name__ == "__main__":
    print("=== Facebook Automation Client - Exemplos ===\n")

    # Descomente o exemplo que quiser testar:

    # example_list_sessions()
    # example_create_ads()
    # example_adjust_budget()
    # example_edit_ads()

    print("\nEdite este arquivo para descomentar e testar os exemplos!")
