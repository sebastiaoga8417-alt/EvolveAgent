"""
Facebook Automation Service
Gerencia sessões, comandos e resultados da automação do Facebook Business Manager
"""

import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class FacebookAutomationService:
    """
    Serviço para gerenciar automação do Facebook Business Manager
    """

    def __init__(self):
        # Armazena sessões ativas
        self.sessions: Dict[str, dict] = {}

        # Fila de comandos por sessão
        self.command_queue: Dict[str, List[dict]] = {}

        # Resultados de comandos executados
        self.command_results: Dict[str, dict] = {}

        # Timeout para sessões inativas (30 minutos)
        self.session_timeout = timedelta(minutes=30)

        logger.info("FacebookAutomationService inicializado")

    def register_session(self, session_id: str, url: str, timestamp: str):
        """
        Registra uma nova sessão do Tampermonkey
        """
        self.sessions[session_id] = {
            "id": session_id,
            "url": url,
            "connected_at": timestamp,
            "last_activity": datetime.now(),
            "status": "connected",
            "commands_executed": 0,
            "commands_pending": 0
        }

        # Inicializa fila de comandos para esta sessão
        if session_id not in self.command_queue:
            self.command_queue[session_id] = []

        logger.info(f"Sessão registrada: {session_id}")

    def is_session_active(self, session_id: str) -> bool:
        """
        Verifica se uma sessão está ativa
        """
        if session_id not in self.sessions:
            return False

        session = self.sessions[session_id]
        last_activity = session.get("last_activity")

        # Verifica timeout
        if last_activity and (datetime.now() - last_activity) > self.session_timeout:
            logger.warning(f"Sessão expirada por inatividade: {session_id}")
            self.disconnect_session(session_id)
            return False

        return session.get("status") == "connected"

    def add_command(self, session_id: str, action: str, data: dict, priority: int = 0) -> str:
        """
        Adiciona um comando à fila de uma sessão
        """
        command_id = str(uuid.uuid4())

        command = {
            "id": command_id,
            "action": action,
            "data": data,
            "priority": priority,
            "created_at": datetime.now().isoformat(),
            "status": "pending"
        }

        if session_id not in self.command_queue:
            self.command_queue[session_id] = []

        self.command_queue[session_id].append(command)

        # Ordena por prioridade (maior prioridade primeiro)
        self.command_queue[session_id].sort(key=lambda x: x["priority"], reverse=True)

        # Atualiza contador de comandos pendentes
        if session_id in self.sessions:
            self.sessions[session_id]["commands_pending"] = len(self.command_queue[session_id])

        logger.info(f"Comando adicionado: {command_id} para sessão {session_id}")

        return command_id

    def get_pending_commands(self, session_id: str, limit: int = 5) -> List[dict]:
        """
        Retorna comandos pendentes para uma sessão
        """
        if not self.is_session_active(session_id):
            return []

        # Atualiza última atividade
        if session_id in self.sessions:
            self.sessions[session_id]["last_activity"] = datetime.now()

        if session_id not in self.command_queue:
            return []

        # Retorna os primeiros N comandos e marca como "em processamento"
        commands = self.command_queue[session_id][:limit]

        for cmd in commands:
            if cmd["status"] == "pending":
                cmd["status"] = "processing"
                cmd["processing_started_at"] = datetime.now().isoformat()

        return commands

    def store_result(self, session_id: str, command_id: str, result: dict, timestamp: str):
        """
        Armazena o resultado de um comando executado
        """
        self.command_results[command_id] = {
            "command_id": command_id,
            "session_id": session_id,
            "result": result,
            "timestamp": timestamp,
            "received_at": datetime.now().isoformat()
        }

        # Remove o comando da fila
        if session_id in self.command_queue:
            self.command_queue[session_id] = [
                cmd for cmd in self.command_queue[session_id]
                if cmd["id"] != command_id
            ]

            # Atualiza contadores
            if session_id in self.sessions:
                self.sessions[session_id]["commands_executed"] += 1
                self.sessions[session_id]["commands_pending"] = len(self.command_queue[session_id])

        logger.info(f"Resultado armazenado para comando: {command_id}")

    def get_command_result(self, command_id: str) -> Optional[dict]:
        """
        Retorna o resultado de um comando
        """
        return self.command_results.get(command_id)

    def get_active_sessions(self) -> List[dict]:
        """
        Retorna lista de sessões ativas
        """
        active_sessions = []

        for session_id, session in list(self.sessions.items()):
            if self.is_session_active(session_id):
                active_sessions.append(session)

        return active_sessions

    def get_session_status(self, session_id: str) -> Optional[dict]:
        """
        Retorna o status de uma sessão
        """
        if session_id not in self.sessions:
            return None

        session = self.sessions[session_id]
        pending_commands = len(self.command_queue.get(session_id, []))

        return {
            **session,
            "is_active": self.is_session_active(session_id),
            "pending_commands": pending_commands
        }

    def disconnect_session(self, session_id: str):
        """
        Desconecta uma sessão
        """
        if session_id in self.sessions:
            self.sessions[session_id]["status"] = "disconnected"
            self.sessions[session_id]["disconnected_at"] = datetime.now().isoformat()

            logger.info(f"Sessão desconectada: {session_id}")

    def cleanup_old_sessions(self, max_age_hours: int = 24):
        """
        Remove sessões antigas
        """
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)

        for session_id, session in list(self.sessions.items()):
            last_activity = session.get("last_activity")

            if last_activity and last_activity < cutoff_time:
                logger.info(f"Removendo sessão antiga: {session_id}")
                del self.sessions[session_id]

                if session_id in self.command_queue:
                    del self.command_queue[session_id]

    def cleanup_old_results(self, max_age_hours: int = 48):
        """
        Remove resultados antigos
        """
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)

        for command_id, result in list(self.command_results.items()):
            received_at_str = result.get("received_at")

            if received_at_str:
                received_at = datetime.fromisoformat(received_at_str)

                if received_at < cutoff_time:
                    logger.info(f"Removendo resultado antigo: {command_id}")
                    del self.command_results[command_id]

    def get_statistics(self) -> dict:
        """
        Retorna estatísticas do serviço
        """
        total_sessions = len(self.sessions)
        active_sessions = len([s for s in self.sessions.values() if s.get("status") == "connected"])
        total_pending_commands = sum(len(queue) for queue in self.command_queue.values())
        total_results = len(self.command_results)

        return {
            "total_sessions": total_sessions,
            "active_sessions": active_sessions,
            "total_pending_commands": total_pending_commands,
            "total_results": total_results
        }
