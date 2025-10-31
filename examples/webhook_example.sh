#!/bin/bash

# ============================================
# Webhook Examples - Facebook Automation
# ============================================

BASE_URL="http://localhost:8888/api/v1/facebook-automation"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Facebook Automation - Webhook Examples ===${NC}\n"

# ============================================
# 1. Listar sessões ativas
# ============================================
echo -e "${GREEN}1. Listando sessões ativas...${NC}"
curl -s -X GET "$BASE_URL/sessions" | jq .
echo -e "\n"

# Salvar session ID
SESSION_ID=$(curl -s -X GET "$BASE_URL/sessions" | jq -r '.sessions[0].id // empty')

if [ -z "$SESSION_ID" ]; then
    echo -e "${RED}❌ Nenhuma sessão ativa encontrada!${NC}"
    echo "Por favor, abra o Facebook Business Manager com o Tampermonkey ativo."
    exit 1
fi

echo -e "${GREEN}✅ Usando sessão: $SESSION_ID${NC}\n"

# ============================================
# 2. Criar anúncios em massa
# ============================================
echo -e "${GREEN}2. Criando anúncios em massa...${NC}"

CREATE_RESPONSE=$(curl -s -X POST "$BASE_URL/create-ads" \
  -H "Content-Type: application/json" \
  -d "{
    \"sessionId\": \"$SESSION_ID\",
    \"ads\": [
      {
        \"campaignName\": \"Campanha Teste Webhook\",
        \"adSetName\": \"Conjunto Teste\",
        \"adName\": \"Anúncio Via Webhook 1\",
        \"budget\": 50.00,
        \"creative\": {
          \"primaryText\": \"Este anúncio foi criado via webhook!\",
          \"headline\": \"Automação Funcionando\",
          \"description\": \"Teste de webhook\"
        }
      },
      {
        \"campaignName\": \"Campanha Teste Webhook\",
        \"adSetName\": \"Conjunto Teste\",
        \"adName\": \"Anúncio Via Webhook 2\",
        \"budget\": 75.00,
        \"creative\": {
          \"primaryText\": \"Segundo anúncio via webhook!\",
          \"headline\": \"Automação em Massa\",
          \"description\": \"Teste 2\"
        }
      }
    ]
  }")

echo "$CREATE_RESPONSE" | jq .

COMMAND_ID=$(echo "$CREATE_RESPONSE" | jq -r '.commandId // empty')

if [ -n "$COMMAND_ID" ]; then
    echo -e "${GREEN}✅ Comando criado: $COMMAND_ID${NC}\n"

    # Aguardar execução
    echo -e "${BLUE}Aguardando execução do comando (30s)...${NC}"
    sleep 30

    # Verificar resultado
    echo -e "${GREEN}3. Verificando resultado do comando...${NC}"
    curl -s -X GET "$BASE_URL/commands/$COMMAND_ID/result" | jq .
    echo -e "\n"
fi

# ============================================
# 4. Ajustar orçamento por porcentagem
# ============================================
echo -e "${GREEN}4. Ajustando orçamento em 20%...${NC}"

# Exemplo com IDs fictícios - substitua pelos seus
curl -s -X POST "$BASE_URL/adjust-budget" \
  -H "Content-Type: application/json" \
  -d "{
    \"sessionId\": \"$SESSION_ID\",
    \"adIds\": [\"12345\", \"67890\"],
    \"percentage\": 20,
    \"operation\": \"increase\"
  }" | jq .

echo -e "\n"

# ============================================
# 5. Editar anúncios em massa
# ============================================
echo -e "${GREEN}5. Pausando anúncios em massa...${NC}"

curl -s -X POST "$BASE_URL/edit-ads" \
  -H "Content-Type: application/json" \
  -d "{
    \"sessionId\": \"$SESSION_ID\",
    \"adIds\": [\"12345\", \"67890\"],
    \"updates\": {
      \"status\": \"PAUSED\"
    }
  }" | jq .

echo -e "\n"

# ============================================
# 6. Status da sessão
# ============================================
echo -e "${GREEN}6. Verificando status da sessão...${NC}"
curl -s -X GET "$BASE_URL/sessions/$SESSION_ID/status" | jq .
echo -e "\n"

# ============================================
# 7. Testar automação
# ============================================
echo -e "${GREEN}7. Testando automação...${NC}"
TEST_RESPONSE=$(curl -s -X POST "$BASE_URL/test-automation?sessionId=$SESSION_ID")
echo "$TEST_RESPONSE" | jq .

TEST_COMMAND_ID=$(echo "$TEST_RESPONSE" | jq -r '.commandId // empty')

if [ -n "$TEST_COMMAND_ID" ]; then
    echo -e "${BLUE}Aguardando resultado do teste (15s)...${NC}"
    sleep 15

    curl -s -X GET "$BASE_URL/commands/$TEST_COMMAND_ID/result" | jq .
fi

echo -e "\n${GREEN}✅ Testes concluídos!${NC}"
