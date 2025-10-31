# 🤖 Facebook Business Automation - Automação em Massa

Sistema completo para automatizar ações em massa no Facebook Business Manager usando Tampermonkey, Webhooks e MCP.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Recursos](#recursos)
- [Arquitetura](#arquitetura)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Uso](#uso)
- [API Reference](#api-reference)
- [Exemplos](#exemplos)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Visão Geral

Este sistema permite automatizar completamente seu Facebook Business Manager, possibilitando:

- ✅ **Criar anúncios em massa** - Crie dezenas de anúncios de uma vez
- ✅ **Editar campanhas em lote** - Modifique múltiplos anúncios simultaneamente
- ✅ **Ajustar orçamentos por %** - Aumente ou diminua verbas em massa por porcentagem
- ✅ **Controle via API/Webhook** - Integre com qualquer sistema
- ✅ **Integração MCP** - Use com Claude e outros assistentes IA
- ✅ **Simulação humana** - Cliques e digitação naturais para evitar detecção

## 🚀 Recursos

### 1. Script Tampermonkey
- Injetado no Facebook Business Manager
- Simula interações humanas (cliques, digitação)
- Polling contínuo para receber comandos
- Interface visual de controle
- Logs detalhados

### 2. Servidor Webhook (FastAPI)
- API REST completa
- Gerenciamento de sessões
- Fila de comandos
- Armazenamento de resultados
- Endpoints documentados

### 3. MCP Server
- Protocolo MCP para IA
- Integração com Claude Code
- Ferramentas especializadas
- Controle assíncrono

### 4. Cliente Python
- Biblioteca completa
- Exemplos práticos
- Retry automático
- Aguarda resultados

---

## 🏗️ Arquitetura

```
┌─────────────────┐
│  Facebook Ads   │
│    Manager      │
└────────┬────────┘
         │
         │ (Tampermonkey)
         ▼
┌─────────────────┐      ┌──────────────┐
│  User Script    │◄────►│   Webhook    │
│  (Browser)      │      │   Server     │
└─────────────────┘      └──────┬───────┘
                                │
                                ▼
                         ┌──────────────┐
                         │  MCP Server  │
                         └──────┬───────┘
                                │
                                ▼
                         ┌──────────────┐
                         │  Your App /  │
                         │   Claude     │
                         └──────────────┘
```

### Fluxo de Trabalho

1. **Instalação**: Tampermonkey script instalado no navegador
2. **Conexão**: Script se conecta ao servidor quando você acessa Facebook Ads
3. **Comando**: Você envia comandos via API, MCP ou Python
4. **Execução**: Script recebe comando e executa as ações no Facebook
5. **Resultado**: Resultado é enviado de volta e pode ser consultado

---

## 📦 Instalação

### Pré-requisitos

- Python 3.8+
- Node.js 16+ (para frontend opcional)
- Google Chrome/Firefox com Tampermonkey
- Acesso ao Facebook Business Manager

### Passo 1: Instalar Tampermonkey

1. Instale a extensão Tampermonkey no seu navegador:
   - [Chrome](https://chrome.google.com/webstore/detail/tampermonkey/dhdgffkkebhmkfjojejmpbldmpobfkfo)
   - [Firefox](https://addons.mozilla.org/en-US/firefox/addon/tampermonkey/)
   - [Edge](https://microsoftedge.microsoft.com/addons/detail/tampermonkey/iikmkjmpaadaobahmlepeloendndfphd)

2. Abra o Tampermonkey Dashboard
3. Clique em "Create a new script"
4. Cole o conteúdo do arquivo `tampermonkey-scripts/facebook-business-automation.user.js`
5. Salve (Ctrl+S)

### Passo 2: Configurar Backend

```bash
# Clone o repositório (se ainda não tiver)
cd /home/user/EvolveAgent

# Instale as dependências
pip install -r evolve_agent/requirements.txt

# Configure variáveis de ambiente (opcional)
cp .env.example .env
```

### Passo 3: Iniciar Servidor

```bash
# Usando Docker (recomendado)
docker compose up -d

# OU manualmente
cd evolve_agent
uvicorn app.main:app --host 0.0.0.0 --port 8888
```

O servidor estará disponível em: `http://localhost:8888`

### Passo 4: Instalar MCP Server (Opcional)

```bash
# Instalar dependências do MCP
cd mcp-server
pip install -r requirements.txt

# Configurar no Claude Code
# Adicione ao seu mcp_config.json:
cp mcp_config.json ~/.config/claude-code/mcp_servers.json
```

---

## ⚙️ Configuração

### Configurar URL do Webhook no Tampermonkey

Por padrão, o script aponta para `http://localhost:8888`. Para mudar:

1. No Tampermonkey, clique no menu do script
2. Selecione "Configurar Webhook URL"
3. Digite a nova URL
4. Reconecte

### Configurar Auto-Connect

Por padrão, o script conecta automaticamente. Para desabilitar:

```javascript
// No script Tampermonkey, linha ~23
const CONFIG = {
    WEBHOOK_URL: 'http://localhost:8888/api/v1/facebook-automation/webhook',
    AUTO_CONNECT: false,  // Mudar para false
    ...
}
```

---

## 🎮 Uso

### Método 1: Via Interface Web do Script

1. Acesse o Facebook Business Manager: `https://business.facebook.com`
2. Aguarde o painel de controle aparecer no canto superior direito
3. Clique em "Conectar" se não conectou automaticamente
4. Use os botões para testar

### Método 2: Via Cliente Python

```python
from examples.facebook_automation_client import FacebookAutomationClient

# Criar cliente
client = FacebookAutomationClient()

# Listar sessões ativas
sessions = client.list_sessions()
print(sessions)

# Obter ID da sessão ativa
session_id = client.get_active_session_id()

# Criar anúncios em massa
ads = [
    {
        "campaignName": "Campanha Teste",
        "adSetName": "Conjunto 1",
        "adName": "Anúncio 1",
        "budget": 50.00,
        "creative": {
            "primaryText": "Texto do anúncio",
            "headline": "Título chamativo",
            "description": "Descrição curta"
        }
    }
]

result = client.create_ads_bulk(session_id, ads)
print(result)
```

### Método 3: Via API REST Direta

```bash
# Listar sessões
curl http://localhost:8888/api/v1/facebook-automation/sessions

# Criar anúncios
curl -X POST http://localhost:8888/api/v1/facebook-automation/create-ads \
  -H "Content-Type: application/json" \
  -d '{
    "sessionId": "fb_auto_123...",
    "ads": [
      {
        "campaignName": "Minha Campanha",
        "adSetName": "Conjunto 1",
        "adName": "Anúncio 1",
        "budget": 100.00
      }
    ]
  }'

# Verificar resultado
curl http://localhost:8888/api/v1/facebook-automation/commands/{commandId}/result
```

### Método 4: Via MCP (com Claude)

```bash
# Iniciar MCP server
python mcp-server/facebook_automation_mcp.py
```

Depois, no Claude Code ou outro cliente MCP:

```
Use the facebook-automation MCP to:
1. List active sessions
2. Create 5 ads for my summer campaign with budget $50 each
```

---

## 📚 API Reference

### Endpoints Principais

#### `GET /api/v1/facebook-automation/sessions`
Lista todas as sessões ativas.

**Response:**
```json
{
  "success": true,
  "sessions": [
    {
      "id": "fb_auto_123...",
      "url": "https://business.facebook.com/...",
      "connected_at": "2024-10-31T10:00:00",
      "status": "connected"
    }
  ]
}
```

#### `POST /api/v1/facebook-automation/create-ads`
Cria anúncios em massa.

**Request:**
```json
{
  "sessionId": "fb_auto_123...",
  "ads": [
    {
      "campaignName": "Campanha Verão",
      "adSetName": "Conjunto Praia",
      "adName": "Anúncio 1",
      "objective": "CONVERSIONS",
      "budget": 100.00,
      "targeting": {
        "ageMin": 18,
        "ageMax": 65,
        "locations": ["BR"],
        "interests": ["Praia", "Viagens"]
      },
      "creative": {
        "primaryText": "Aproveite o verão!",
        "headline": "Ofertas especiais",
        "description": "Até 50% OFF"
      },
      "publish": true
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "message": "Comando agendado para criar 1 anúncios",
  "commandId": "cmd_456...",
  "sessionId": "fb_auto_123..."
}
```

#### `POST /api/v1/facebook-automation/adjust-budget`
Ajusta orçamento por porcentagem.

**Request:**
```json
{
  "sessionId": "fb_auto_123...",
  "adIds": ["12345", "67890"],
  "percentage": 20,
  "operation": "increase"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Comando agendado para ajustar orçamento de 2 anúncios em 20%",
  "commandId": "cmd_789..."
}
```

#### `GET /api/v1/facebook-automation/commands/{commandId}/result`
Obtém resultado de um comando.

**Response:**
```json
{
  "success": true,
  "result": {
    "command_id": "cmd_456...",
    "result": {
      "success": true,
      "result": [
        {
          "success": true,
          "data": {...},
          "result": {"status": "created", "name": "Anúncio 1"}
        }
      ]
    }
  }
}
```

---

## 💡 Exemplos

### Exemplo 1: Criar 10 Anúncios Variando o Texto

```python
from examples.facebook_automation_client import FacebookAutomationClient

client = FacebookAutomationClient()
session_id = client.get_active_session_id()

# Gerar variações
ads = []
for i in range(1, 11):
    ads.append({
        "campaignName": "Campanha Black Friday",
        "adSetName": f"Conjunto Eletrônicos {i}",
        "adName": f"Anúncio Variação {i}",
        "budget": 50.00,
        "creative": {
            "primaryText": f"Oferta {i}: Não perca esta oportunidade!",
            "headline": f"Black Friday - Oferta {i}",
            "description": "Descontos incríveis"
        }
    })

result = client.create_ads_bulk(session_id, ads)
print(f"Criando {len(ads)} anúncios...")

# Aguarda resultado
command_id = result["commandId"]
final = client.wait_for_command_result(command_id, max_wait=180)
print(f"Resultado: {final}")
```

### Exemplo 2: Ajustar Orçamento de Anúncios com Melhor Performance

```python
# Suponha que você tenha IDs dos top performers
top_ad_ids = ["123", "456", "789"]

# Aumenta orçamento em 30%
result = client.adjust_budget_percentage(
    session_id=session_id,
    ad_ids=top_ad_ids,
    percentage=30,
    operation="increase"
)

print("Orçamento aumentado em 30% para top performers")
```

### Exemplo 3: Pausar Anúncios com Baixa Performance

```python
# IDs dos anúncios com baixa performance
poor_performers = ["111", "222", "333"]

# Pausa todos
updates = {"status": "PAUSED"}
result = client.edit_ads_bulk(session_id, poor_performers, updates)

print(f"Pausados {len(poor_performers)} anúncios")
```

### Exemplo 4: Criar Campanha Completa com Múltiplos Conjuntos

```python
# Campanha com 3 públicos diferentes
audiences = [
    {"name": "Jovens 18-25", "ageMin": 18, "ageMax": 25},
    {"name": "Adultos 26-40", "ageMin": 26, "ageMax": 40},
    {"name": "Maduros 41+", "ageMin": 41, "ageMax": 65}
]

ads = []
for audience in audiences:
    for i in range(1, 4):  # 3 anúncios por público
        ads.append({
            "campaignName": "Campanha Natal 2024",
            "adSetName": f"Conjunto {audience['name']}",
            "adName": f"Anúncio {audience['name']} - Variação {i}",
            "budget": 75.00,
            "targeting": {
                "ageMin": audience["ageMin"],
                "ageMax": audience["ageMax"],
                "locations": ["BR"]
            },
            "creative": {
                "primaryText": f"Ofertas especiais para {audience['name']}!",
                "headline": "Natal 2024",
                "description": "Presentes com desconto"
            }
        })

# Total: 9 anúncios (3 públicos x 3 variações)
result = client.create_ads_bulk(session_id, ads)
print(f"Criando campanha completa com {len(ads)} anúncios")
```

---

## 🔧 Troubleshooting

### Problema: Script não conecta

**Soluções:**
1. Verifique se o servidor está rodando: `curl http://localhost:8888/api/v1/facebook-automation/sessions`
2. Abra o console do navegador (F12) e procure por erros
3. Verifique a URL do webhook no Tampermonkey
4. Desabilite outras extensões que possam interferir

### Problema: Comandos não executam

**Soluções:**
1. Verifique se a sessão está ativa: `GET /sessions`
2. Confirme que você está na página correta do Facebook Ads Manager
3. Verifique logs do navegador (console)
4. Aguarde mais tempo - alguns comandos podem levar minutos

### Problema: Seletores não encontrados

**Soluções:**
1. O Facebook muda frequentemente os seletores do DOM
2. Abra o arquivo do script e atualize os seletores em `SELECTORS`
3. Use o modo debug: `CONFIG.DEBUG = true`
4. Inspecione os elementos no Facebook e ajuste os seletores

### Problema: Automação detectada

**Soluções:**
1. Aumente os delays entre ações
2. Use apenas em sua própria conta
3. Não execute muitas ações de uma vez
4. Execute durante horário comercial normal

### Problema: Timeout ao aguardar resultado

**Soluções:**
1. Aumente `max_wait` ao chamar `wait_for_command_result()`
2. Verifique se o comando foi realmente executado no navegador
3. Consulte manualmente: `GET /commands/{commandId}/result`

---

## 🛡️ Avisos Importantes

### Termos de Uso

⚠️ **Este script é para uso educacional e automação legítima de suas próprias contas.**

- ✅ Use apenas em suas próprias contas do Facebook Business
- ✅ Respeite os Termos de Serviço do Facebook
- ✅ Não use para spam ou atividades maliciosas
- ✅ Mantenha ritmo natural de automação
- ❌ Não compartilhe credenciais
- ❌ Não abuse da API

### Limitações

- O Facebook pode mudar a estrutura da página a qualquer momento
- Seletores podem precisar de atualização
- Não há garantia de funcionamento contínuo
- Use por sua conta e risco

### Boas Práticas

1. **Teste primeiro**: Use com poucos anúncios antes de escalar
2. **Monitore**: Acompanhe os logs e resultados
3. **Backup**: Sempre tenha backup dos dados importantes
4. **Moderação**: Não execute milhares de ações de uma vez
5. **Horários**: Execute durante horário normal de trabalho

---

## 📝 Changelog

### v1.0.0 (2024-10-31)
- ✨ Lançamento inicial
- ✅ Script Tampermonkey completo
- ✅ Servidor webhook FastAPI
- ✅ MCP server
- ✅ Cliente Python
- ✅ Documentação completa
- ✅ Exemplos práticos

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

---

## 👨‍💻 Suporte

Se você tiver problemas ou dúvidas:

1. Verifique a seção [Troubleshooting](#troubleshooting)
2. Abra uma issue no GitHub
3. Consulte os exemplos em `examples/`

---

## 🎓 Recursos Adicionais

- [Documentação do Facebook Marketing API](https://developers.facebook.com/docs/marketing-apis)
- [Tampermonkey Documentation](https://www.tampermonkey.net/documentation.php)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MCP Protocol](https://modelcontextprotocol.io/)

---

**Desenvolvido com ❤️ para o EvolveAgent**
