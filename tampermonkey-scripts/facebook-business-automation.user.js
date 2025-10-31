// ==UserScript==
// @name         Facebook Business Manager - Automação em Massa
// @namespace    http://tampermonkey.net/
// @version      1.0.0
// @description  Automatiza criação, edição e ajustes de anúncios em massa no Facebook Business Manager
// @author       EvolveAgent
// @match        https://business.facebook.com/*
// @match        https://www.facebook.com/adsmanager/*
// @match        https://adsmanager.facebook.com/*
// @icon         https://www.google.com/s2/favicons?sz=64&domain=facebook.com
// @grant        GM_xmlhttpRequest
// @grant        GM_setValue
// @grant        GM_getValue
// @grant        GM_registerMenuCommand
// @grant        GM_notification
// @connect      localhost
// @connect      127.0.0.1
// @connect      *
// @run-at       document-start
// ==/UserScript==

(function() {
    'use strict';

    // ============================================
    // CONFIGURAÇÕES
    // ============================================
    const CONFIG = {
        WEBHOOK_URL: GM_getValue('webhook_url', 'http://localhost:8888/api/v1/facebook-automation/webhook'),
        POLL_INTERVAL: GM_getValue('poll_interval', 2000), // Intervalo de verificação de comandos
        AUTO_CONNECT: GM_getValue('auto_connect', true),
        DEBUG: GM_getValue('debug_mode', true)
    };

    // ============================================
    // UTILITÁRIOS E HELPERS
    // ============================================
    const Logger = {
        log: (msg, data = null) => {
            if (CONFIG.DEBUG) {
                console.log(`[FB Auto] ${msg}`, data || '');
            }
        },
        error: (msg, error = null) => {
            console.error(`[FB Auto Error] ${msg}`, error || '');
        },
        success: (msg) => {
            console.log(`[FB Auto Success] ✓ ${msg}`);
        }
    };

    const Notifier = {
        show: (title, message, type = 'info') => {
            GM_notification({
                title: `FB Automation - ${title}`,
                text: message,
                timeout: 5000
            });
        }
    };

    // ============================================
    // SELETORES DO FACEBOOK BUSINESS
    // ============================================
    const SELECTORS = {
        // Ads Manager
        createButton: '[data-testid="create-button"], [aria-label*="Create"], button:contains("Create")',
        campaignNameInput: 'input[aria-label*="Campaign name"], input[placeholder*="campaign"]',
        adsetNameInput: 'input[aria-label*="Ad set name"], input[placeholder*="ad set"]',
        adNameInput: 'input[aria-label*="Ad name"], input[placeholder*="ad name"]',
        budgetInput: 'input[aria-label*="Budget"], input[placeholder*="budget"]',
        saveButton: '[data-testid="save-button"], button[aria-label*="Publish"], button:contains("Publish")',

        // Seletores para edição em massa
        checkbox: 'input[type="checkbox"][aria-label*="Select"]',
        editButton: 'button[aria-label*="Edit"], button:contains("Edit")',
        bulkEditButton: 'button[aria-label*="Bulk"], button:contains("Bulk")',

        // Seletores de tabela de anúncios
        adRow: '[role="row"][data-id], tr[data-objectid]',
        adName: '[data-testid="ad-name"], [aria-label*="Ad name"]',
        adStatus: '[aria-label*="Status"]',

        // Orçamento
        budgetCell: '[data-testid="budget"], td:contains("$"), [aria-label*="Budget"]',
        budgetEditIcon: '[aria-label*="Edit budget"]',

        // Navegação
        menuCampaigns: 'a[href*="/campaigns"], [data-testid="campaigns-tab"]',
        menuAdSets: 'a[href*="/adsets"], [data-testid="adsets-tab"]',
        menuAds: 'a[href*="/ads"], [data-testid="ads-tab"]',
    };

    // ============================================
    // CLASSE DE AUTOMAÇÃO DO FACEBOOK
    // ============================================
    class FacebookAutomation {
        constructor() {
            this.isProcessing = false;
            this.commandQueue = [];
            this.currentTask = null;
        }

        // Espera um elemento aparecer no DOM
        async waitForElement(selector, timeout = 10000) {
            const startTime = Date.now();

            while (Date.now() - startTime < timeout) {
                const element = document.querySelector(selector);
                if (element && element.offsetParent !== null) {
                    return element;
                }
                await this.sleep(100);
            }

            throw new Error(`Elemento não encontrado: ${selector}`);
        }

        // Espera múltiplos elementos
        async waitForElements(selector, timeout = 10000) {
            const startTime = Date.now();

            while (Date.now() - startTime < timeout) {
                const elements = document.querySelectorAll(selector);
                if (elements.length > 0) {
                    return Array.from(elements);
                }
                await this.sleep(100);
            }

            return [];
        }

        // Simula clique humano
        async humanClick(element) {
            if (!element) return false;

            // Scroll até o elemento
            element.scrollIntoView({ behavior: 'smooth', block: 'center' });
            await this.sleep(200 + Math.random() * 300);

            // Simula movimento do mouse
            const rect = element.getBoundingClientRect();
            const mouseoverEvent = new MouseEvent('mouseover', {
                bubbles: true,
                cancelable: true,
                view: window,
                clientX: rect.left + rect.width / 2,
                clientY: rect.top + rect.height / 2
            });
            element.dispatchEvent(mouseoverEvent);
            await this.sleep(50 + Math.random() * 100);

            // Clique
            element.click();
            await this.sleep(100 + Math.random() * 200);

            return true;
        }

        // Preenche input simulando digitação humana
        async humanType(element, text, clearFirst = true) {
            if (!element) return false;

            element.focus();
            await this.sleep(100 + Math.random() * 200);

            if (clearFirst) {
                element.value = '';
                element.dispatchEvent(new Event('input', { bubbles: true }));
                await this.sleep(50);
            }

            // Digita caractere por caractere
            for (let i = 0; i < text.length; i++) {
                element.value += text[i];
                element.dispatchEvent(new Event('input', { bubbles: true }));
                element.dispatchEvent(new Event('change', { bubbles: true }));
                await this.sleep(30 + Math.random() * 70);
            }

            element.blur();
            await this.sleep(100);

            return true;
        }

        sleep(ms) {
            return new Promise(resolve => setTimeout(resolve, ms));
        }

        // ============================================
        // CRIAÇÃO DE ANÚNCIOS EM MASSA
        // ============================================
        async createAdsBulk(adsData) {
            Logger.log('Iniciando criação em massa de anúncios', adsData);
            const results = [];

            for (let i = 0; i < adsData.length; i++) {
                const adData = adsData[i];
                Logger.log(`Criando anúncio ${i + 1}/${adsData.length}`, adData);

                try {
                    const result = await this.createSingleAd(adData);
                    results.push({
                        success: true,
                        data: adData,
                        result: result
                    });
                    Logger.success(`Anúncio criado: ${adData.name}`);
                } catch (error) {
                    Logger.error(`Erro ao criar anúncio: ${adData.name}`, error);
                    results.push({
                        success: false,
                        data: adData,
                        error: error.message
                    });
                }

                // Delay entre criações
                await this.sleep(1000 + Math.random() * 2000);
            }

            return results;
        }

        async createSingleAd(adData) {
            // Clica no botão de criar
            const createBtn = await this.waitForElement(SELECTORS.createButton);
            await this.humanClick(createBtn);
            await this.sleep(1500);

            // Seleciona o tipo de campanha (se especificado)
            if (adData.objective) {
                await this.selectObjective(adData.objective);
            }

            // Preenche nome da campanha
            if (adData.campaignName) {
                const campaignInput = await this.waitForElement(SELECTORS.campaignNameInput);
                await this.humanType(campaignInput, adData.campaignName);
            }

            // Continua para próximo step
            await this.clickContinue();
            await this.sleep(2000);

            // Preenche nome do conjunto de anúncios
            if (adData.adSetName) {
                const adSetInput = await this.waitForElement(SELECTORS.adsetNameInput);
                await this.humanType(adSetInput, adData.adSetName);
            }

            // Preenche orçamento
            if (adData.budget) {
                await this.setBudget(adData.budget);
            }

            // Configurações de segmentação (se fornecidas)
            if (adData.targeting) {
                await this.setTargeting(adData.targeting);
            }

            // Continua para criação do anúncio
            await this.clickContinue();
            await this.sleep(2000);

            // Preenche nome do anúncio
            if (adData.adName) {
                const adInput = await this.waitForElement(SELECTORS.adNameInput);
                await this.humanType(adInput, adData.adName);
            }

            // Configurações criativas (texto, imagens, etc)
            if (adData.creative) {
                await this.setCreative(adData.creative);
            }

            // Salva/Publica o anúncio
            if (adData.publish !== false) {
                await this.clickPublish();
            }

            return { status: 'created', name: adData.adName };
        }

        async selectObjective(objective) {
            // Implementação para selecionar objetivo da campanha
            const objectiveSelector = `[data-testid*="${objective}"], button:contains("${objective}")`;
            try {
                const btn = await this.waitForElement(objectiveSelector, 5000);
                await this.humanClick(btn);
            } catch (error) {
                Logger.error(`Objetivo não encontrado: ${objective}`);
            }
        }

        async setBudget(budget) {
            try {
                const budgetInput = await this.waitForElement(SELECTORS.budgetInput);
                await this.humanType(budgetInput, budget.toString());
            } catch (error) {
                Logger.error('Erro ao definir orçamento', error);
            }
        }

        async setTargeting(targeting) {
            // Implementação de segmentação
            Logger.log('Configurando segmentação', targeting);

            // Age range
            if (targeting.ageMin || targeting.ageMax) {
                // Implementar seleção de idade
            }

            // Locations
            if (targeting.locations) {
                // Implementar seleção de localização
            }

            // Interests
            if (targeting.interests) {
                // Implementar seleção de interesses
            }
        }

        async setCreative(creative) {
            Logger.log('Configurando criativo', creative);

            // Texto do anúncio
            if (creative.primaryText) {
                const textSelector = 'textarea[placeholder*="primary"], textarea[aria-label*="Primary"]';
                try {
                    const textarea = await this.waitForElement(textSelector, 5000);
                    await this.humanType(textarea, creative.primaryText);
                } catch (error) {
                    Logger.error('Erro ao adicionar texto primário');
                }
            }

            // Headline
            if (creative.headline) {
                const headlineSelector = 'input[placeholder*="headline"], input[aria-label*="Headline"]';
                try {
                    const input = await this.waitForElement(headlineSelector, 5000);
                    await this.humanType(input, creative.headline);
                } catch (error) {
                    Logger.error('Erro ao adicionar headline');
                }
            }

            // Description
            if (creative.description) {
                const descSelector = 'input[placeholder*="description"], textarea[aria-label*="Description"]';
                try {
                    const input = await this.waitForElement(descSelector, 5000);
                    await this.humanType(input, creative.description);
                } catch (error) {
                    Logger.error('Erro ao adicionar descrição');
                }
            }
        }

        async clickContinue() {
            const continueSelectors = [
                'button[aria-label*="Continue"]',
                'button:contains("Continue")',
                'button:contains("Next")',
                '[data-testid="continue-button"]'
            ];

            for (const selector of continueSelectors) {
                try {
                    const btn = await this.waitForElement(selector, 2000);
                    await this.humanClick(btn);
                    return true;
                } catch (error) {
                    continue;
                }
            }

            Logger.error('Botão Continue não encontrado');
            return false;
        }

        async clickPublish() {
            try {
                const publishBtn = await this.waitForElement(SELECTORS.saveButton);
                await this.humanClick(publishBtn);
                await this.sleep(2000);
                return true;
            } catch (error) {
                Logger.error('Erro ao publicar', error);
                return false;
            }
        }

        // ============================================
        // EDIÇÃO EM MASSA
        // ============================================
        async editAdsBulk(editData) {
            Logger.log('Iniciando edição em massa', editData);
            const results = [];

            const { adIds, updates } = editData;

            for (const adId of adIds) {
                try {
                    await this.selectAdById(adId);
                    await this.sleep(500);
                } catch (error) {
                    Logger.error(`Erro ao selecionar anúncio: ${adId}`, error);
                }
            }

            // Clica em editar em massa
            try {
                const editBtn = await this.waitForElement(SELECTORS.bulkEditButton);
                await this.humanClick(editBtn);
                await this.sleep(1500);

                // Aplica as atualizações
                await this.applyBulkUpdates(updates);

                results.push({ success: true, count: adIds.length });
            } catch (error) {
                Logger.error('Erro na edição em massa', error);
                results.push({ success: false, error: error.message });
            }

            return results;
        }

        async selectAdById(adId) {
            const adRow = document.querySelector(`[data-id="${adId}"], [data-objectid="${adId}"]`);
            if (!adRow) {
                throw new Error(`Anúncio não encontrado: ${adId}`);
            }

            const checkbox = adRow.querySelector(SELECTORS.checkbox);
            if (checkbox && !checkbox.checked) {
                await this.humanClick(checkbox);
            }
        }

        async applyBulkUpdates(updates) {
            // Status
            if (updates.status) {
                await this.updateStatus(updates.status);
            }

            // Budget
            if (updates.budget) {
                await this.updateBudget(updates.budget);
            }

            // Schedule
            if (updates.schedule) {
                await this.updateSchedule(updates.schedule);
            }
        }

        async updateStatus(status) {
            const statusSelector = `button[aria-label*="Status"], select[aria-label*="Status"]`;
            try {
                const statusBtn = await this.waitForElement(statusSelector, 5000);
                await this.humanClick(statusBtn);
                await this.sleep(500);

                const optionSelector = `[role="option"]:contains("${status}"), button:contains("${status}")`;
                const option = await this.waitForElement(optionSelector, 3000);
                await this.humanClick(option);
            } catch (error) {
                Logger.error('Erro ao atualizar status', error);
            }
        }

        async updateBudget(budget) {
            try {
                const budgetInput = await this.waitForElement(SELECTORS.budgetInput, 5000);
                await this.humanType(budgetInput, budget.toString());
            } catch (error) {
                Logger.error('Erro ao atualizar orçamento', error);
            }
        }

        async updateSchedule(schedule) {
            Logger.log('Atualizando agendamento', schedule);
            // Implementação de atualização de agendamento
        }

        // ============================================
        // AJUSTE DE ORÇAMENTO EM MASSA (%)
        // ============================================
        async adjustBudgetByPercentage(adjustData) {
            Logger.log('Ajustando orçamentos por porcentagem', adjustData);
            const { adIds, percentage, operation } = adjustData; // operation: 'increase' ou 'decrease'
            const results = [];

            for (const adId of adIds) {
                try {
                    const currentBudget = await this.getCurrentBudget(adId);
                    if (!currentBudget) continue;

                    const multiplier = operation === 'increase'
                        ? (1 + percentage / 100)
                        : (1 - percentage / 100);

                    const newBudget = Math.round(currentBudget * multiplier * 100) / 100;

                    await this.updateAdBudget(adId, newBudget);

                    results.push({
                        success: true,
                        adId,
                        oldBudget: currentBudget,
                        newBudget: newBudget
                    });

                    Logger.success(`Orçamento atualizado: ${adId} - ${currentBudget} → ${newBudget}`);
                } catch (error) {
                    Logger.error(`Erro ao ajustar orçamento: ${adId}`, error);
                    results.push({
                        success: false,
                        adId,
                        error: error.message
                    });
                }

                await this.sleep(500 + Math.random() * 1000);
            }

            return results;
        }

        async getCurrentBudget(adId) {
            const adRow = document.querySelector(`[data-id="${adId}"], [data-objectid="${adId}"]`);
            if (!adRow) return null;

            const budgetCell = adRow.querySelector(SELECTORS.budgetCell);
            if (!budgetCell) return null;

            const budgetText = budgetCell.textContent.trim();
            const budgetMatch = budgetText.match(/[\d,]+\.?\d*/);

            if (budgetMatch) {
                return parseFloat(budgetMatch[0].replace(',', ''));
            }

            return null;
        }

        async updateAdBudget(adId, newBudget) {
            // Seleciona o anúncio
            await this.selectAdById(adId);
            await this.sleep(300);

            // Abre edição
            const adRow = document.querySelector(`[data-id="${adId}"], [data-objectid="${adId}"]`);
            const editIcon = adRow.querySelector(SELECTORS.budgetEditIcon);

            if (editIcon) {
                await this.humanClick(editIcon);
                await this.sleep(1000);

                const budgetInput = await this.waitForElement(SELECTORS.budgetInput, 3000);
                await this.humanType(budgetInput, newBudget.toString());

                // Salva
                const saveBtn = await this.waitForElement(SELECTORS.saveButton, 3000);
                await this.humanClick(saveBtn);
                await this.sleep(1500);
            }
        }

        // ============================================
        // OBTER DADOS DE ANÚNCIOS
        // ============================================
        async getAdsData(filters = {}) {
            Logger.log('Coletando dados de anúncios', filters);
            const adsData = [];

            const adRows = await this.waitForElements(SELECTORS.adRow);

            for (const row of adRows) {
                try {
                    const adData = this.extractAdDataFromRow(row);

                    // Aplica filtros
                    if (filters.status && adData.status !== filters.status) {
                        continue;
                    }

                    adsData.push(adData);
                } catch (error) {
                    Logger.error('Erro ao extrair dados do anúncio', error);
                }
            }

            return adsData;
        }

        extractAdDataFromRow(row) {
            const adId = row.getAttribute('data-id') || row.getAttribute('data-objectid');
            const nameEl = row.querySelector(SELECTORS.adName);
            const statusEl = row.querySelector(SELECTORS.adStatus);
            const budgetEl = row.querySelector(SELECTORS.budgetCell);

            return {
                id: adId,
                name: nameEl ? nameEl.textContent.trim() : null,
                status: statusEl ? statusEl.textContent.trim() : null,
                budget: budgetEl ? budgetEl.textContent.trim() : null,
            };
        }
    }

    // ============================================
    // COMUNICAÇÃO COM WEBHOOK
    // ============================================
    class WebhookClient {
        constructor(automation) {
            this.automation = automation;
            this.sessionId = this.generateSessionId();
            this.isConnected = false;
            this.pollTimer = null;
        }

        generateSessionId() {
            return `fb_auto_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
        }

        async connect() {
            Logger.log('Conectando ao servidor webhook...');

            try {
                const response = await this.makeRequest('/connect', {
                    method: 'POST',
                    data: {
                        sessionId: this.sessionId,
                        url: window.location.href,
                        timestamp: new Date().toISOString()
                    }
                });

                if (response.success) {
                    this.isConnected = true;
                    Logger.success('Conectado ao servidor webhook');
                    Notifier.show('Conectado', 'Automação ativa e aguardando comandos');
                    this.startPolling();
                } else {
                    throw new Error(response.message);
                }
            } catch (error) {
                Logger.error('Erro ao conectar', error);
                Notifier.show('Erro', 'Falha ao conectar com servidor');
            }
        }

        startPolling() {
            if (this.pollTimer) {
                clearInterval(this.pollTimer);
            }

            this.pollTimer = setInterval(() => {
                this.checkForCommands();
            }, CONFIG.POLL_INTERVAL);

            Logger.log('Polling iniciado');
        }

        stopPolling() {
            if (this.pollTimer) {
                clearInterval(this.pollTimer);
                this.pollTimer = null;
            }
        }

        async checkForCommands() {
            if (this.automation.isProcessing) {
                return; // Não busca novos comandos se já está processando
            }

            try {
                const response = await this.makeRequest('/commands', {
                    method: 'GET',
                    params: { sessionId: this.sessionId }
                });

                if (response.commands && response.commands.length > 0) {
                    for (const command of response.commands) {
                        await this.executeCommand(command);
                    }
                }
            } catch (error) {
                // Silencioso - polling contínuo
                if (CONFIG.DEBUG) {
                    Logger.error('Erro ao verificar comandos', error);
                }
            }
        }

        async executeCommand(command) {
            Logger.log('Executando comando', command);
            this.automation.isProcessing = true;

            try {
                let result;

                switch (command.action) {
                    case 'create_ads':
                        result = await this.automation.createAdsBulk(command.data);
                        break;

                    case 'edit_ads':
                        result = await this.automation.editAdsBulk(command.data);
                        break;

                    case 'adjust_budget':
                        result = await this.automation.adjustBudgetByPercentage(command.data);
                        break;

                    case 'get_ads':
                        result = await this.automation.getAdsData(command.data || {});
                        break;

                    default:
                        throw new Error(`Ação desconhecida: ${command.action}`);
                }

                await this.sendResult(command.id, { success: true, result });
                Logger.success(`Comando executado: ${command.action}`);
                Notifier.show('Sucesso', `${command.action} executado com sucesso`);

            } catch (error) {
                Logger.error('Erro ao executar comando', error);
                await this.sendResult(command.id, {
                    success: false,
                    error: error.message
                });
                Notifier.show('Erro', `Falha ao executar ${command.action}`);
            } finally {
                this.automation.isProcessing = false;
            }
        }

        async sendResult(commandId, result) {
            try {
                await this.makeRequest('/result', {
                    method: 'POST',
                    data: {
                        sessionId: this.sessionId,
                        commandId: commandId,
                        result: result,
                        timestamp: new Date().toISOString()
                    }
                });
            } catch (error) {
                Logger.error('Erro ao enviar resultado', error);
            }
        }

        makeRequest(endpoint, options = {}) {
            return new Promise((resolve, reject) => {
                const url = CONFIG.WEBHOOK_URL + endpoint;
                const params = options.params || {};
                const queryString = Object.keys(params)
                    .map(key => `${key}=${encodeURIComponent(params[key])}`)
                    .join('&');

                const fullUrl = queryString ? `${url}?${queryString}` : url;

                GM_xmlhttpRequest({
                    method: options.method || 'GET',
                    url: fullUrl,
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    data: options.data ? JSON.stringify(options.data) : undefined,
                    timeout: 10000,
                    onload: (response) => {
                        try {
                            const data = JSON.parse(response.responseText);
                            resolve(data);
                        } catch (error) {
                            reject(new Error('Resposta inválida do servidor'));
                        }
                    },
                    onerror: (error) => {
                        reject(new Error('Erro de conexão'));
                    },
                    ontimeout: () => {
                        reject(new Error('Timeout da requisição'));
                    }
                });
            });
        }

        disconnect() {
            this.stopPolling();
            this.isConnected = false;
            Logger.log('Desconectado do webhook');
        }
    }

    // ============================================
    // INTERFACE DE CONTROLE
    // ============================================
    class ControlPanel {
        constructor(automation, webhookClient) {
            this.automation = automation;
            this.webhookClient = webhookClient;
            this.panel = null;
        }

        create() {
            const panel = document.createElement('div');
            panel.id = 'fb-automation-panel';
            panel.style.cssText = `
                position: fixed;
                top: 60px;
                right: 10px;
                width: 320px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 12px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.3);
                color: white;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                z-index: 999999;
                padding: 20px;
                font-size: 14px;
            `;

            panel.innerHTML = `
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <h3 style="margin: 0; font-size: 18px; font-weight: 600;">FB Automation</h3>
                    <button id="fb-auto-minimize" style="background: rgba(255,255,255,0.2); border: none; color: white; cursor: pointer; padding: 5px 10px; border-radius: 5px; font-size: 12px;">−</button>
                </div>

                <div id="fb-auto-content">
                    <div style="background: rgba(255,255,255,0.1); padding: 10px; border-radius: 8px; margin-bottom: 15px;">
                        <div style="font-size: 12px; opacity: 0.9; margin-bottom: 5px;">Status:</div>
                        <div id="fb-auto-status" style="font-weight: 600;">Aguardando conexão...</div>
                    </div>

                    <div style="background: rgba(255,255,255,0.1); padding: 10px; border-radius: 8px; margin-bottom: 15px;">
                        <div style="font-size: 12px; opacity: 0.9; margin-bottom: 5px;">Session ID:</div>
                        <div style="font-size: 11px; font-family: monospace; word-break: break-all;">${this.webhookClient.sessionId}</div>
                    </div>

                    <button id="fb-auto-connect" style="width: 100%; padding: 12px; background: rgba(255,255,255,0.9); border: none; border-radius: 8px; color: #667eea; font-weight: 600; cursor: pointer; font-size: 14px; margin-bottom: 10px;">
                        Conectar
                    </button>

                    <button id="fb-auto-test" style="width: 100%; padding: 10px; background: rgba(255,255,255,0.2); border: none; border-radius: 8px; color: white; font-weight: 500; cursor: pointer; font-size: 13px;">
                        Testar Automação
                    </button>

                    <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid rgba(255,255,255,0.2); font-size: 11px; opacity: 0.8;">
                        Webhook: ${CONFIG.WEBHOOK_URL}
                    </div>
                </div>
            `;

            document.body.appendChild(panel);
            this.panel = panel;

            // Event listeners
            document.getElementById('fb-auto-minimize').addEventListener('click', () => this.toggle());
            document.getElementById('fb-auto-connect').addEventListener('click', () => this.connect());
            document.getElementById('fb-auto-test').addEventListener('click', () => this.test());

            return panel;
        }

        toggle() {
            const content = document.getElementById('fb-auto-content');
            if (content.style.display === 'none') {
                content.style.display = 'block';
            } else {
                content.style.display = 'none';
            }
        }

        async connect() {
            await this.webhookClient.connect();
            this.updateStatus('Conectado e aguardando comandos', '#4ade80');
        }

        async test() {
            Notifier.show('Teste', 'Executando teste de automação...');
            Logger.log('Teste de automação iniciado');

            // Teste simples: coletar dados dos anúncios visíveis
            const adsData = await this.automation.getAdsData();
            Logger.log('Dados coletados:', adsData);
            Notifier.show('Teste Concluído', `${adsData.length} anúncios encontrados`);
        }

        updateStatus(text, color = '#4ade80') {
            const statusEl = document.getElementById('fb-auto-status');
            if (statusEl) {
                statusEl.textContent = text;
                statusEl.style.color = color;
            }
        }
    }

    // ============================================
    // INICIALIZAÇÃO
    // ============================================
    function init() {
        // Aguarda o DOM estar pronto
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', init);
            return;
        }

        Logger.log('Iniciando Facebook Business Automation');

        // Cria instâncias
        const automation = new FacebookAutomation();
        const webhookClient = new WebhookClient(automation);
        const controlPanel = new ControlPanel(automation, webhookClient);

        // Aguarda a página carregar completamente
        setTimeout(() => {
            controlPanel.create();

            // Auto-connect se habilitado
            if (CONFIG.AUTO_CONNECT) {
                setTimeout(() => {
                    webhookClient.connect();
                }, 2000);
            }
        }, 3000);

        // Menu commands do Tampermonkey
        GM_registerMenuCommand('Conectar/Reconectar', () => {
            webhookClient.connect();
        });

        GM_registerMenuCommand('Desconectar', () => {
            webhookClient.disconnect();
        });

        GM_registerMenuCommand('Configurar Webhook URL', () => {
            const url = prompt('Digite a URL do webhook:', CONFIG.WEBHOOK_URL);
            if (url) {
                GM_setValue('webhook_url', url);
                CONFIG.WEBHOOK_URL = url;
                Logger.log('Webhook URL atualizada:', url);
            }
        });

        GM_registerMenuCommand('Testar Automação', async () => {
            const adsData = await automation.getAdsData();
            console.log('Dados dos anúncios:', adsData);
            alert(`Encontrados ${adsData.length} anúncios na página atual`);
        });

        Logger.success('Facebook Business Automation carregado!');
    }

    // Inicia quando o script carregar
    init();
})();
