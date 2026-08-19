<div align="center">
  <p><strong>Assistente WhatsApp geral com IA — responde perguntas, imagens e áudios</strong></p>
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

Este projeto é um **assistente pessoal para WhatsApp** baseado em IA. Diferente de um bot de atendimento com menu, ele responde a **qualquer mensagem** de forma conversacional e útil: perguntas, explicações, cálculos, resumos, traduções, ideias e tarefas do dia a dia.

A arquitetura separa a **camada de comunicação com o WhatsApp** (Node.js + Baileys) da **lógica da IA** (Python + FastAPI + Groq), mantendo a base escalável e fácil de evoluir.

---

## Objetivo do bot

Funcionar como um **assistente geral** que o usuário aciona no WhatsApp:

- toda mensagem de texto que **começa com `/`** é enviada à IA e respondida
- mensagens de texto sem a barra `/` são ignoradas
- imagens são analisadas pela IA (visão computacional)
- áudios são transcritos e depois respondidos pela IA

Não há menu, fluxos de vendas ou atendimento humano: o bot apenas **responde** quando acionado com `/`, usando o modelo de IA configurado.

---

## Como usar

O bot **só responde quando a mensagem começa com `/`**. Exemplo:

```text
/me fale qual a capital do Brasil
```

A barra `/` no início é removida antes de enviar o texto à IA, então `/qual a capital do Brasil?` e `/me fale qual a capital do Brasil` funcionam da mesma forma.

Mensagens **sem** a barra inicial (ex: `qual a capital do Brasil?`) são ignoradas — o bot não responde.

Se enviar apenas `/`, o bot avisa que está ativo e pede sua pergunta.

---

## Funcionalidades

| Funcionalidade | Detalhes |
|---|---|
| **IA (Groq)** | Respostas inteligentes com fallback automático entre modelos |
| **Assistente geral** | Qualquer texto é respondido (sem menu nem comandos de atendimento) |
| **Visão computacional** | Análise de imagens com Groq Vision |
| **Transcrição de áudio** | Áudios do WhatsApp convertidos em texto com faster-whisper e respondidos |
| **Banco de dados** | SQLite com clientes e histórico de conversas |
| **Cache de respostas** | Evita consultas repetidas para perguntas frequentes |
| **Histórico** | Mensagens e respostas salvas automaticamente |
| **Endpoints REST** | API para consultar clientes e conversas |
| **Whitelisting** | Controle de números permitidos |
| **Testes automatizados** | Suite em pytest |
| **Rate limiting** | Proteção para evitar abuso de requisições |
| **Webhook assíncrono** | Processamento em background |
| **Grupos** | Suporte opcional para mensagens vindas de grupos |

---

## Arquitetura

```text
WhatsApp (cliente) → Gateway Node.js → FastAPI Python → IA + Banco
```

### Fluxo geral

```text
Usuário envia mensagem (texto, imagem ou áudio)
       ↓
Gateway recebe e encaminha via webhook
       ↓
FastAPI registra a mensagem e número
       ↓
Texto → IA (assistente) | Imagem → Visão da IA | Áudio → Transcrição → IA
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
python -m pytest tests/ -q
```

> O projeto já possui testes para o fluxo do assistente (texto, imagem, áudio e remoção da barra `/`).

---

## Configuração (.env)

O bot lê as configurações de um arquivo `.env` na pasta `bot/`. **Variáveis de ambiente têm precedência sobre o banco de dados / dashboard** — se a variável estiver definida no `.env`, ela sobrescreve o valor salvo no painel administrativo.

| Variável | Padrão | Descrição |
|---|---|---|
| `GATEWAY_URL` | `http://localhost:3001` | URL do gateway Node.js |
| `DATABASE_URL` | `sqlite:///./bot.db` | String de conexão do banco |
| `ENCRYPTION_KEY` | auto | Chave de criptografia dos segredos do banco |
| `GROQ_API_KEY` | — | Chave da API Groq (obrigatória para a IA) |
| `GROQ_BASE_URL` | `https://api.groq.com/openai/v1` | Base URL da API compatível com OpenAI |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Modelo de chat primário |
| `VISION_MODEL` | `llama-3.2-11b-vision-preview` | Modelo de visão (imagens) |
| `WHISPER_MODEL` | `base` | Modelo de transcrição de áudio (faster-whisper) |
| `WHITELIST_ENABLED` | `false` | Se `true`, só números da whitelist são atendidos |
| `WHITELIST` | — | Lista de números separados por vírgula (ex.: `551198...,552199...`); usada quando `WHITELIST_ENABLED=true` |
| `GROUP_ENABLED` | `false` | Se `true`, o bot responde em grupos (`@g.us`) |

Exemplo de `.env`:

```env
GROQ_API_KEY=gsk_xxx
GROQ_MODEL=openai/gpt-oss-120b
VISION_MODEL=llama-3.2-11b-vision-preview
WHISPER_MODEL=base
WHITELIST_ENABLED=true
WHITELIST=5521999999999
GROUP_ENABLED=true
```

> Após editar o `.env`, reinicie o bot (ou aguarde o hot-reload) para que as variáveis sejam relidas pelo `load_dotenv()`.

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
│   │   └── ai.py            # Groq (chat + visão) + faster-whisper + ASSISTANT_PROMPT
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

## Personalização

### Alterar o comportamento do assistente

Edite `ASSISTANT_PROMPT` em `bot/handlers/ai.py`. Ele define como a IA se comporta ao responder qualquer mensagem:

```python
ASSISTANT_PROMPT = """Você é um assistente pessoal útil e conversacional...
Regras:
- Responda em português brasileiro.
- Seja direto, claro e objetivo.
- Use formatação WhatsApp (*negrito* para ênfase)."""
```

> O `SYSTEM_PROMPT` original (focado em atendimento/vendas) deixou de ser usado pelo fluxo principal. Para voltar a um comportamento específico, basta ajustar `ASSISTANT_PROMPT`.

### Alterar o modelo de transcrição

```bash
# No banco SQLite diretamente:
sqlite3 bot.db "UPDATE admin_config SET value='small' WHERE key='whisper_model';"
```

Ou defina a chave `whisper_model` no `.env` do bot. Padrão: `base`. A transcrição roda em CPU com `int8` e não bloqueia o event loop (executa em thread separada).

---

## Modelos de IA

### Chat (texto)

| Modelo | Contexto | Observação |
|---|---|---|
| `openai/gpt-oss-120b` | 128K | Padrão (variável `GROQ_MODEL`) |
| `openai/gpt-oss-20b` | 128K | Fallback automático |

O modelo primário é definido por `GROQ_MODEL` (ou `groq_model` no banco/dashboard). Em caso de falha (exceto 401), o bot tenta automaticamente os modelos de fallback em ordem. **Os nomes exatos de modelo dependem da sua conta Groq** — use `GET https://api.groq.com/openai/v1/models` (com sua `GROQ_API_KEY`) para listar os disponíveis.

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

---

## Banco de Dados

O SQLite é criado automaticamente em `bot/bot.db` com tabelas gerenciadas por **Alembic** (migrations em `bot/alembic/versions/`):

| Tabela | Descrição | Campos principais |
|---|---|---|
| `clientes` | Dados dos clientes | telefone, nome, estado, dados (JSON) |
| `conversas` | Histórico de mensagens | telefone, mensagem, resposta, tipo (texto/imagem/transcricao) |
| `respostas_cache` | Cache de respostas da IA | pergunta, resposta, modelo, hits (contador) |
| `admin_config` | Config. chave-valor | key, value (valores sensíveis criptografados) |

> Para alterar o schema, edite os modelos em `database.py`, gere uma migration com `alembic revision --autogenerate` e aplique com `alembic upgrade head`.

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
| `POST` | `/webhook` | Webhook recebido do gateway (processa a mensagem) |
| `GET` | `/api/setup-status` | Status da configuração |
| `POST` | `/api/setup` | Configuração inicial |
| `GET` | `/api/stats` | Estatísticas do sistema |
| `GET` | `/api/conversas/{telefone}` | Histórico de conversas de um número |
| `GET` | `/api/whitelist` | Listar whitelist |
| `PUT` | `/api/whitelist` | Atualizar whitelist |
| `GET` | `/api/settings` | Listar configurações |
| `PUT` | `/api/settings` | Atualizar configurações |
| `POST` | `/api/send` | Enviar mensagem manualmente |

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
