# 🚀 Quick Start - Facebook Business Automation

Guia rápido de 5 minutos para começar a automatizar seus anúncios do Facebook!

## ⚡ Setup Rápido

### 1. Instalar Tampermonkey (2 min)

1. Instale o Tampermonkey: [Chrome](https://chrome.google.com/webstore/detail/tampermonkey/dhdgffkkebhmkfjojejmpbldmpobfkfo) | [Firefox](https://addons.mozilla.org/en-US/firefox/addon/tampermonkey/)

2. Abra o Tampermonkey Dashboard → "Create new script"

3. Cole todo o conteúdo de `tampermonkey-scripts/facebook-business-automation.user.js`

4. Salve (Ctrl+S ou Cmd+S)

✅ Pronto! O script está instalado.

---

### 2. Iniciar Servidor (1 min)

```bash
# Na pasta do projeto
docker compose up -d

# OU sem Docker:
cd evolve_agent
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8888
```

✅ Servidor rodando em `http://localhost:8888`

---

### 3. Conectar ao Facebook (1 min)

1. Abra o Facebook Business Manager: https://business.facebook.com

2. Navegue até Ads Manager: https://adsmanager.facebook.com

3. Aguarde 3 segundos - um painel roxo aparecerá no canto superior direito

4. Clique em **"Conectar"**

✅ Você está conectado! O Session ID aparecerá no painel.

---

### 4. Testar Automação (1 min)

#### Opção A: Via Painel (mais fácil)

No painel roxo do Tampermonkey, clique em **"Testar Automação"**

#### Opção B: Via Terminal

```bash
# Testar se está funcionando
curl http://localhost:8888/api/v1/facebook-automation/sessions
```

Você deve ver sua sessão ativa!

✅ Funcionando!

---

## 🎯 Primeiro Uso

### Criar Seu Primeiro Anúncio via Python

1. Copie o Session ID do painel

2. Execute:

```python
import requests

# Substitua pelo seu Session ID
SESSION_ID = "fb_auto_1234..."

# Dados do anúncio
payload = {
    "sessionId": SESSION_ID,
    "ads": [
        {
            "campaignName": "Minha Primeira Campanha Automatizada",
            "adSetName": "Conjunto Teste",
            "adName": "Anúncio Teste 1",
            "budget": 50.00,
            "creative": {
                "primaryText": "Este anúncio foi criado automaticamente!",
                "headline": "Automação Funciona!",
                "description": "Teste de automação"
            }
        }
    ]
}

# Enviar comando
response = requests.post(
    "http://localhost:8888/api/v1/facebook-automation/create-ads",
    json=payload
)

result = response.json()
print(f"Comando enviado! ID: {result['commandId']}")

# Aguardar alguns segundos e verificar resultado
import time
time.sleep(10)

command_id = result['commandId']
result_response = requests.get(
    f"http://localhost:8888/api/v1/facebook-automation/commands/{command_id}/result"
)

print("Resultado:", result_response.json())
```

3. Volte ao Facebook e veja seu anúncio sendo criado! 🎉

---

## 🔥 Casos de Uso Comuns

### Criar 10 Anúncios de Uma Vez

```python
from examples.facebook_automation_client import FacebookAutomationClient

client = FacebookAutomationClient()
session_id = client.get_active_session_id()

ads = [
    {
        "campaignName": "Black Friday 2024",
        "adSetName": f"Conjunto {i}",
        "adName": f"Anúncio {i}",
        "budget": 50.00,
        "creative": {
            "primaryText": f"Oferta especial {i}!",
            "headline": "Black Friday",
            "description": "Não perca!"
        }
    }
    for i in range(1, 11)
]

result = client.create_ads_bulk(session_id, ads)
print(f"Criando 10 anúncios... Command ID: {result['commandId']}")
```

### Aumentar Orçamento em 25%

```python
client = FacebookAutomationClient()
session_id = client.get_active_session_id()

# IDs dos seus anúncios
ad_ids = ["12345", "67890", "11111"]

result = client.adjust_budget_percentage(
    session_id=session_id,
    ad_ids=ad_ids,
    percentage=25,
    operation="increase"  # ou "decrease" para diminuir
)

print(f"Orçamento ajustado! Command ID: {result['commandId']}")
```

### Pausar Anúncios em Massa

```python
ad_ids = ["12345", "67890"]
updates = {"status": "PAUSED"}

result = client.edit_ads_bulk(session_id, ad_ids, updates)
print(f"Anúncios pausados! Command ID: {result['commandId']}")
```

---

## 🎨 Interface Visual

O painel do Tampermonkey mostra:

```
╔══════════════════════════════════╗
║  FB Automation                   ║
╠══════════════════════════════════╣
║  Status: Conectado ✓             ║
║  Session ID: fb_auto_123...      ║
║                                  ║
║  [  Conectar  ]                  ║
║  [  Testar Automação  ]          ║
║                                  ║
║  Webhook: http://localhost:8888  ║
╚══════════════════════════════════╝
```

---

## 📊 Monitoramento

### Ver Sessões Ativas

```bash
curl http://localhost:8888/api/v1/facebook-automation/sessions | jq
```

### Ver Status da Sessão

```bash
curl http://localhost:8888/api/v1/facebook-automation/sessions/{sessionId}/status | jq
```

### Ver Resultado de Comando

```bash
curl http://localhost:8888/api/v1/facebook-automation/commands/{commandId}/result | jq
```

---

## ⚠️ Problemas Comuns

| Problema | Solução |
|----------|---------|
| Painel não aparece | Verifique se está no Ads Manager e recarregue a página |
| "Sessão não encontrada" | Copie o Session ID correto do painel |
| Comando não executa | Aguarde mais tempo ou verifique os logs do console (F12) |
| Servidor não responde | Verifique se está rodando: `curl http://localhost:8888/api/v1/facebook-automation/sessions` |

---

## 📚 Próximos Passos

1. ✅ Leia a documentação completa: [FACEBOOK_AUTOMATION_README.md](./FACEBOOK_AUTOMATION_README.md)
2. ✅ Explore os exemplos: [examples/facebook_automation_client.py](./examples/facebook_automation_client.py)
3. ✅ Configure o MCP para usar com Claude
4. ✅ Integre com seus sistemas existentes

---

## 🆘 Ajuda

- **Console do navegador** (F12): Ver logs em tempo real
- **Menu Tampermonkey**: Opções de configuração
- **API Docs**: http://localhost:8888/docs (FastAPI auto-docs)

---

## 🎉 Você está pronto!

Agora você pode automatizar completamente seu Facebook Business Manager!

**Dica Pro**: Comece devagar, teste com poucos anúncios primeiro e depois escale! 🚀

---

**Desenvolvido para EvolveAgent** | [Documentação Completa](./FACEBOOK_AUTOMATION_README.md)
