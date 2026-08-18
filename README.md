<div align="center">
  <h1>RYOTECH</h1>
  <p><strong>Bot WhatsApp para startup de tecnologia — sites, apps, automações, design, dados e APIs</strong></p>
  <p>
    <img src="https://img.shields.io/badge/Node.js-22.x-339933?logo=node.js&logoColor=white" alt="Node.js">
    <img src="https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white" alt="FastAPI">
    <img src="https://img.shields.io/badge/Groq_API-OpenAI%20compatível-F55036?logo=groq&logoColor=white" alt="Groq">
    <img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  </p>
</div>

---

## Sobre

Este projeto é um bot para WhatsApp de uma startup de tecnologia digital, com foco em criação de soluções sob medida para empresas e negócios que precisam de:

- sites e landing pages
- aplicativos web/mobile
- automações de processo
- design e UX/UI
- dashboards e análise de dados
- APIs e integrações
- software personalizado

O bot combina **menu interativo**, **respostas com IA**, **processamento de imagens e áudio**, **reuniões e agendamentos**, e fluxo claro para captar leads e vendas por WhatsApp.

A arquitetura separa a **camada de comunicação com o WhatsApp** (Node.js + Baileys) da **lógica de negócios** (Python + FastAPI), mantendo a base escalável e fácil de evoluir.

---

## Objetivo do bot

O bot funciona como um **atendente digital para a startup**, permitindo que o cliente:

- conheça os serviços
- peça informações
- agende reunião/demo
- fale com o bot
- solicite orçamento
- fale com atendimento humano

Ele foi pensado para atuar como um canal de geração de demanda e suporte inicial para clientes que chegam pelo WhatsApp.

---

## Funcionalidades

| Funcionalidade | Detalhes |
|---|---|
| **Menu interativo** | Serviços, reunião, conversa com IA, orçamento, atendimento |
| **IA (Groq)** | Respostas inteligentes com fallback automático entre modelos |
| **Visão computacional** | Análise de imagens com Groq Vision |
| **Transcrição de áudio** | Áudios do WhatsApp convertidos em texto com faster-whisper |
| **Agendamento** | Fluxo para demo/reunião com coleta de dados do cliente |
| **Solicitação de orçamento** | Coleta do pedido, geração automática de proposta comercial (IA) e abertura de chamado no CRM |
| **Atendimento humano** | Opção para encaminhar para pessoa ou time |
| **Banco de dados** | SQLite com clientes, conversas, agendamentos e cache |
| **Cache de respostas** | Evita consultas repetidas para perguntas frequentes |
| **Histórico** | Mensagens e respostas salvas automaticamente |
| **Endpoints REST** | API para consultar clientes, conversas e configurações |
| **Dashboard web** | Painel administrativo para gestão e configurações |
| **Autenticação** | Senha protegida e tokens de acesso |
| **Whitelisting** | Controle de números permitidos |
| **Testes automatizados** | Suite em pytest |
| **Migrações** | Alembic para gestão de schema |
| **Rate limiting** | Proteção para evitar abuso de requisições |
| **Webhook assíncrono** | Processamento em background |
| **Grupos** | Suporte opcional para mensagens vindas de grupos |

---

## Menu do bot

O fluxo principal do bot está em:

- 1 → Soluções & Serviços
- 2 → Agendar reunião
- 3 → Falar com o Bot
- 4 → Falar com atendente
- 5 → Sair
- 6 → Solicitar orçamento
- 7 → Agendar demo

Além disso, o bot aceita atalhos como:

- /menu
- /solucoes
- /site
- /app
- /automacao
- /dados
- /orcamento
- /reuniao

---

## Arquitetura

```text
WhatsApp (cliente) → Gateway Node.js → FastAPI Python → IA + Banco + Dashboard
```

### Fluxo geral

```text
Usuário envia mensagem
       ↓
Gateway recebe e encaminha via webhook
       ↓
FastAPI valida mensagem e número
       ↓
Bot verifica menu/estado/IA
       ↓
Resposta enviada de volta ao WhatsApp
       ↓
Dados armazenados no banco
```

---

## Começando

### Pré-requisitos

- Node.js 18+
- Python 3.11+
- Conta na Groq para usar a API de IA

### 1. Instalar dependências

```bash
cd gateway
npm install

cd ../bot
pip install -r requirements.txt
```

### 2. Executar o gateway

```bash
cd gateway
npm start
```

Escaneie o QR code no WhatsApp para conectar o número.

### 3. Executar o bot

Em outro terminal:

```bash
cd bot
python main.py
```

A API ficará disponível em:

```text
http://localhost:8000
```

### 4. Rodar testes

```bash
cd bot
python -m pytest tests/test_menu.py -q
```

> O projeto já possui testes de regressão para o menu e os atalhos do bot.

---

## Estrutura do projeto

```text
bot-whatsapp/
├── README.md
├── bot/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── security.py
│   ├── schemas.py
│   ├── handlers/
│   │   ├── ai.py
│   │   ├── menu.py
│   │   └── taky.py
│   ├── tests/
│   └── requirements.txt
├── gateway/
│   ├── index.js
│   └── package.json
└── .gitignore
```

---

## Tecnologias usadas

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Groq API
- faster-whisper
- Node.js
- Baileys
- Alembic
- pytest

---

## Próximos passos

A proposta para evoluir o bot é ampliar o canal comercial em WhatsApp com:

- fluxo de vendas mais estruturado
- ~~proposta de orçamento automatizada~~ ✅ **implementada** (opção 6 gera proposta via IA, persiste em `propostas` e envia ao cliente)
- segmentação por tipo de cliente
- automações por categoria de serviço
- integração com CRM ou planilhas
- painel administrativo mais completo

Se quiser, o próximo passo pode ser transformar este bot em uma solução mais "agência de tecnologia" com branding, mensagens premium e fluxos de conversão mais agressivos.

---

## Observações

Este README reflete o posicionamento atual do projeto como startup tecnológica digital, com foco em serviços de software e tecnologia, e não em um nicho específico de mercado.

╔══════════════════════╗
║       ATENDIMENTO     ║
╚══════════════════════╝

1 Informações
2 Agendar horário
3 Falar com o Bot 🤖
4 Falar com atendente
5 Abrir chamado 🎯
6 Agendar reunião 📅
7 Sair
```

### Opções do menu

| Opção | Nome | Para quem | O que gera |
|---|---|---|---|
| **1** | Informações | Qualquer cliente | Resposta automática com horários, pagamentos, contato |
| **2** | Agendar horário | Cliente que quer **contratar um serviço** (ex: design, consultoria) | Registro na tabela `agendamentos` |
| **3** | Falar com o Bot | Cliente que quer tirar dúvidas ou conversar | Resposta da IA (Groq) com histórico |
| **4** | Falar com atendente | Cliente que quer falar com um humano | Mensagem fixa de transferência |
| **5** | Abrir chamado | Cliente que precisa de **um desenvolvimento ou solução** | Tarefa no Kanban (Taky) |
| **6** | Agendar reunião | Cliente que quer **conversar com o time** sobre um projeto | Tarefa `[Reunião]` no Kanban (Taky) |
| **7** | Sair | Cliente que quer encerrar | Mensagem de despedida |

---

## Endpoints da API

### Gateway (porta 3001)

| Método | Rota | Descrição | Corpo (JSON) |
|---|---|---|---|
| `GET` | `/health` | Status da conexão | — |
| `POST` | `/send` | Enviar mensagem de texto | `{ "to": "5511999998888@s.whatsapp.net", "text": "Olá" }` |
| `POST` | `/send-buttons` | Enviar botões interativos | `{ "to": "...", "text": "...", "buttons": [...] }` |
| `POST` | `/send-image` | Enviar imagem | `{ "to": "...", "imageUrl": "...", "text": "opcional" }` |

### Bot (porta 8000)

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/webhook` | Webhook recebido do gateway |
| `GET` | `/clientes` | Listar todos os clientes |
| `GET` | `/agendamentos` | Listar todos os agendamentos |
| `GET` | `/propostas` | Listar propostas de orçamento geradas automaticamente |
| `POST` | `/admin/login` | Login no dashboard |
| `GET` | `/admin/` | Dashboard web |
| `GET` | `/api/setup-status` | Status da configuração |
| `POST` | `/api/setup` | Configuração inicial |
| `GET` | `/api/stats` | Estatísticas do sistema |
| `GET` | `/api/conversas/{telefone}` | Conversas de um cliente |
| `PUT` | `/api/agendamentos/{id}` | Atualizar status do agendamento |
| `PUT` | `/api/clientes/{telefone}/nome` | Editar nome do cliente |
| `GET` | `/api/whitelist` | Listar whitelist |
| `PUT` | `/api/whitelist` | Atualizar whitelist |
| `GET` | `/api/settings` | Listar configurações |
| `PUT` | `/api/settings` | Atualizar configurações |
| `POST` | `/api/send` | Enviar mensagem manualmente |

---

## Modelos de IA

### Chat (texto)

| Modelo | Contexto | Observação |
|---|---|---|
| `grok-2-1212` | — | Padrão (configurável) |
| `openai/gpt-oss-120b` | 32K | Primeiro fallback |
| `gemma2-9b-it` | 8K | Segundo fallback |
| `llama-3.3-70b-versatile` | 128K | Terceiro fallback |
| `mixtral-8x7b-32768` | 32K | Quarto fallback |

O modelo primário é configurável no dashboard ou via API. Em caso de falha (exceto 401), o bot tenta automaticamente os modelos de fallback em ordem.

### Visão (imagem)

| Modelo | Uso |
|---|---|
| `llama-3.2-11b-vision-preview` | Tentativa principal |
| `llava-v1.5-7b` | Fallback |

### Transcrição (áudio)

| Modelo | Tamanho | RAM | Qualidade |
|---|---|---|---|
| `tiny` | 75 MB | ~1 GB | Básica |
| `base` | 150 MB | ~1.5 GB | Padrão (recomendado) |
| `small` | 500 MB | ~2 GB | Boa |
| `medium` | 1.5 GB | ~5 GB | Muito boa |
| `large-v3` | 3 GB | ~10 GB | Excelente |

> Configure com a chave `whisper_model` no banco ou via dashboard (em breve). Padrão: `base`. A transcrição roda em CPU com `int8` e não bloqueia o event loop (executa em thread separada).

---

## Banco de Dados

O SQLite é criado automaticamente em `bot/bot.db` com 5 tabelas gerenciadas por **Alembic** (migrations em `bot/alembic/versions/`):

| Tabela | Descrição | Campos principais |
|---|---|---|
| `clientes` | Dados dos clientes | telefone, nome, estado (máq. estados), dados (JSON) |
| `conversas` | Histórico de mensagens | telefone, mensagem, resposta, tipo (texto/imagem/transcricao) |
| `agendamentos` | Agendamentos | telefone, nome, data_hora, servico, status |
| `respostas_cache` | Cache de respostas da IA | pergunta, resposta, modelo, hits (contador) |
| `propostas` | Propostas de orçamento geradas pela IA | telefone, titulo, descricao, proposta_texto, modelo |
| `admin_config` | Config. chave-valor | key, value (valores sensíveis criptografados) |

> Para alterar o schema, edite os modelos em `database.py`, gere uma migration com `alembic revision --autogenerate` e aplique com `alembic upgrade head`.

---

## Personalização

### Alterar o menu

Edite as constantes em `bot/handlers/menu.py`:

```python
INFORMACOES = """📌 *Horários:* Seg-Sex 8h-18h | Sáb 8h-12h
📌 *Formas de pagamento:* Cartão, PIX, Boleto
📌 *Prazo de entrega:* Até 3 dias úteis"""
```

### Alterar o prompt da IA

Edite `SYSTEM_PROMPT` em `bot/handlers/ai.py`:

```python
SYSTEM_PROMPT = """Você é um assistente de atendimento...
Regras:
- Seja educado, profissional e objetivo
- Responda em português brasileiro"""
```

### Alterar o modelo de transcrição

```bash
# No banco SQLite diretamente:
sqlite3 bot.db "UPDATE admin_config SET value='small' WHERE key='whisper_model';"
```

Ou adicione a chave no código em `_get_whisper_model()` em `bot/handlers/ai.py`.

---

## Integração com Taky (Kanban)

O bot pode criar **chamados** e **reuniões** como tarefas no [Taky](https://github.com/anomalyco/taky) — um sistema de gerenciamento de projetos no estilo Kanban.

### Configuração

As credenciais são armazenadas no banco (`admin_config`) e podem ser gerenciadas via dashboard:

| Chave | Descrição |
|---|---|
| `taky_api_url` | URL base do backend Taky (ex: `http://localhost:8000`) |
| `taky_email` | E-mail de admin do Taky |
| `taky_password` | Senha do admin do Taky |
| `taky_default_project_id` | ID do projeto onde as tarefas serão criadas |
| `taky_default_user_id` | ID do usuário que será o responsável padrão |

### Fluxo

1. Cliente seleciona **5 - Abrir chamado** ou **6 - Agendar reunião**
2. Bot coleta título, descrição/data e confirma
3. Bot autentica na API do Taky e cria uma tarefa via `POST /tasks`
4. Cliente recebe confirmação no WhatsApp

> Se o Taky não estiver configurado, o bot aceita o chamado/reunião e exibe um aviso.

---

## Estrutura do Projeto

```
bot-whatsapp/
├── gateway/                    #  Conexão WhatsApp (Node.js)
│   ├── index.js                #    Gateway Baileys + Express + pino
│   ├── package.json            #    Dependências Node.js
│   └── .env                    #    Configurações do gateway
│
├── bot/                        #  Lógica do bot (Python)
│   ├── main.py                 #    FastAPI (webhook + endpoints + dashboard)
│   ├── config.py               #    Variáveis de ambiente + structlog
│   ├── database.py             #    Modelos SQLite + CRUD + criptografia
│   ├── security.py             #    bcrypt (senha) + Fernet (API key)
│   ├── schemas.py              #    Pydantic (validação de entrada)
│   ├── .env                    #    Chave da API + configurações
│   ├── requirements.txt        #    Dependências Python
│   ├── alembic.ini             #    Config do Alembic
│   ├── alembic/                #    Migrações do banco
│   │   ├── env.py              #    Config do ambiente Alembic
│   │   └── versions/           #    Arquivos de migração
│   ├── static/
│   │   └── dashboard.html      #    Dashboard administrativo
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── menu.py             #    Textos e estados do menu
│   │   ├── ai.py               #    Groq (chat+vision) + faster-whisper
│   │   └── taky.py             #    Integração com Taky (tarefas)
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_menu.py        #    9 testes do fluxo de menu
│       └── test_security.py    #    4 testes de hash/criptografia
│
├── .gitignore
└── README.md
```

---

## Observações

- O Baileys usa o protocolo do WhatsApp Web — o número precisa estar **ativo no WhatsApp** e o celular precisa ter **conexão com internet** para manter o pareamento.
- O gateway tem **auto-reconnect** com proteção contra reconexão paralela — em caso de queda, tenta reconectar após 5 segundos.
- Se o dispositivo for **deslogado**, delete a pasta `gateway/auth_info/` e reinicie o gateway para gerar um novo QR code.
- `ENCRYPTION_KEY` é **auto-gerada** na primeira execução e persistida no banco SQLite. Você pode sobrescrever definindo a variável no `.env`.
- O faster-whisper baixa o modelo automaticamente na primeira transcrição (~150 MB para `base`). O download acontece uma vez e fica cacheado.
- Execute os testes com `python -m pytest tests/ -v` dentro da pasta `bot/`.
- As migrações de banco são gerenciadas pelo **Alembic**. Após alterar os modelos, rode `alembic revision --autogenerate -m "descricao"` e depois `alembic upgrade head` dentro de `bot/`.
- O webhook é processado de forma **assíncrona** (BackgroundTasks). O gateway tem **retry exponencial** (3 tentativas: 1s/5s/15s) em caso de falha.
- O bot tem **hot-reload** ativado (`uvicorn --reload`) — alterações no código Python são detectadas automaticamente, sem necessidade de reiniciar o servidor.

---

## Licença

MIT
