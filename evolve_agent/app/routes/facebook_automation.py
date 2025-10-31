"""
Facebook Business Automation Routes
Endpoints para controlar automação do Facebook Business Manager via Tampermonkey
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
import logging

from ..services.facebook_automation_service import FacebookAutomationService

router = APIRouter()
logger = logging.getLogger(__name__)

# Instância do serviço
fb_service = FacebookAutomationService()


# ============================================
# SCHEMAS
# ============================================

class ConnectRequest(BaseModel):
    sessionId: str
    url: str
    timestamp: str


class CommandRequest(BaseModel):
    action: str  # create_ads, edit_ads, adjust_budget, get_ads
    data: dict
    priority: Optional[int] = 0


class AdData(BaseModel):
    name: Optional[str] = None
    campaignName: Optional[str] = None
    adSetName: Optional[str] = None
    adName: Optional[str] = None
    objective: Optional[str] = None
    budget: Optional[float] = None
    targeting: Optional[dict] = None
    creative: Optional[dict] = None
    publish: Optional[bool] = True


class BulkCreateAdsRequest(BaseModel):
    sessionId: str
    ads: List[AdData]


class BulkEditAdsRequest(BaseModel):
    sessionId: str
    adIds: List[str]
    updates: dict


class AdjustBudgetRequest(BaseModel):
    sessionId: str
    adIds: List[str]
    percentage: float
    operation: str  # increase or decrease


class CommandResult(BaseModel):
    sessionId: str
    commandId: str
    result: dict
    timestamp: str


# ============================================
# ENDPOINTS
# ============================================

@router.post("/webhook/connect")
async def connect_session(request: ConnectRequest):
    """
    Conecta uma nova sessão do Tampermonkey ao servidor
    """
    try:
        fb_service.register_session(
            session_id=request.sessionId,
            url=request.url,
            timestamp=request.timestamp
        )

        logger.info(f"Nova sessão conectada: {request.sessionId}")

        return {
            "success": True,
            "message": "Sessão conectada com sucesso",
            "sessionId": request.sessionId
        }
    except Exception as e:
        logger.error(f"Erro ao conectar sessão: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/webhook/commands")
async def get_commands(sessionId: str):
    """
    Retorna comandos pendentes para uma sessão específica
    """
    try:
        commands = fb_service.get_pending_commands(sessionId)

        return {
            "success": True,
            "commands": commands
        }
    except Exception as e:
        logger.error(f"Erro ao buscar comandos: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/webhook/result")
async def receive_result(result: CommandResult):
    """
    Recebe o resultado de um comando executado pelo Tampermonkey
    """
    try:
        fb_service.store_result(
            session_id=result.sessionId,
            command_id=result.commandId,
            result=result.result,
            timestamp=result.timestamp
        )

        logger.info(f"Resultado recebido para comando: {result.commandId}")

        return {
            "success": True,
            "message": "Resultado recebido com sucesso"
        }
    except Exception as e:
        logger.error(f"Erro ao processar resultado: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/create-ads")
async def create_ads_bulk(request: BulkCreateAdsRequest):
    """
    Envia comando para criar anúncios em massa
    """
    try:
        # Valida se a sessão existe
        if not fb_service.is_session_active(request.sessionId):
            raise HTTPException(
                status_code=404,
                detail="Sessão não encontrada. Certifique-se de que o Tampermonkey está conectado."
            )

        # Cria o comando
        command_id = fb_service.add_command(
            session_id=request.sessionId,
            action="create_ads",
            data=[ad.dict() for ad in request.ads]
        )

        logger.info(f"Comando de criação em massa agendado: {command_id}")

        return {
            "success": True,
            "message": f"Comando agendado para criar {len(request.ads)} anúncios",
            "commandId": command_id,
            "sessionId": request.sessionId
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao criar comando: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/edit-ads")
async def edit_ads_bulk(request: BulkEditAdsRequest):
    """
    Envia comando para editar anúncios em massa
    """
    try:
        if not fb_service.is_session_active(request.sessionId):
            raise HTTPException(status_code=404, detail="Sessão não encontrada")

        command_id = fb_service.add_command(
            session_id=request.sessionId,
            action="edit_ads",
            data={
                "adIds": request.adIds,
                "updates": request.updates
            }
        )

        logger.info(f"Comando de edição em massa agendado: {command_id}")

        return {
            "success": True,
            "message": f"Comando agendado para editar {len(request.adIds)} anúncios",
            "commandId": command_id
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao criar comando: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/adjust-budget")
async def adjust_budget(request: AdjustBudgetRequest):
    """
    Ajusta orçamento de anúncios por porcentagem
    """
    try:
        if not fb_service.is_session_active(request.sessionId):
            raise HTTPException(status_code=404, detail="Sessão não encontrada")

        command_id = fb_service.add_command(
            session_id=request.sessionId,
            action="adjust_budget",
            data={
                "adIds": request.adIds,
                "percentage": request.percentage,
                "operation": request.operation
            }
        )

        logger.info(f"Comando de ajuste de orçamento agendado: {command_id}")

        return {
            "success": True,
            "message": f"Comando agendado para ajustar orçamento de {len(request.adIds)} anúncios em {request.percentage}%",
            "commandId": command_id
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao criar comando: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions")
async def list_sessions():
    """
    Lista todas as sessões ativas
    """
    try:
        sessions = fb_service.get_active_sessions()

        return {
            "success": True,
            "sessions": sessions,
            "count": len(sessions)
        }
    except Exception as e:
        logger.error(f"Erro ao listar sessões: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}/status")
async def get_session_status(session_id: str):
    """
    Retorna o status de uma sessão específica
    """
    try:
        status = fb_service.get_session_status(session_id)

        if not status:
            raise HTTPException(status_code=404, detail="Sessão não encontrada")

        return {
            "success": True,
            "status": status
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao buscar status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/commands/{command_id}/result")
async def get_command_result(command_id: str):
    """
    Retorna o resultado de um comando específico
    """
    try:
        result = fb_service.get_command_result(command_id)

        if not result:
            return {
                "success": False,
                "message": "Resultado ainda não disponível ou comando não encontrado"
            }

        return {
            "success": True,
            "result": result
        }
    except Exception as e:
        logger.error(f"Erro ao buscar resultado: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/sessions/{session_id}")
async def disconnect_session(session_id: str):
    """
    Desconecta uma sessão
    """
    try:
        fb_service.disconnect_session(session_id)

        logger.info(f"Sessão desconectada: {session_id}")

        return {
            "success": True,
            "message": "Sessão desconectada com sucesso"
        }
    except Exception as e:
        logger.error(f"Erro ao desconectar sessão: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test-automation")
async def test_automation(sessionId: str):
    """
    Envia um comando de teste para verificar se a automação está funcionando
    """
    try:
        if not fb_service.is_session_active(sessionId):
            raise HTTPException(status_code=404, detail="Sessão não encontrada")

        command_id = fb_service.add_command(
            session_id=sessionId,
            action="get_ads",
            data={}
        )

        return {
            "success": True,
            "message": "Comando de teste enviado",
            "commandId": command_id
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao enviar teste: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
