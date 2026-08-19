# Bot WhatsApp — FastAPI + Groq + Baileys
# Recebe webhooks do gateway Node.js, processa como assistente geral (IA) e envia respostas de volta.
import hashlib
import os
import secrets
from datetime import datetime
from contextlib import asynccontextmanager
from pathlib import Path

import structlog
from fastapi import FastAPI, Request, HTTPException, Depends, BackgroundTasks
from fastapi.responses import HTMLResponse
from httpx import AsyncClient, Limits
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from sqlalchemy.orm import Session

from config import GATEWAY_URL
from database import init_db, get_db, SessionLocal, Cliente, Conversa, Agendamento, Proposta, get_config, set_config
from handlers.ai import ask_ai, ask_ai_with_image, transcribe_audio, is_configured as ai_configured, ASSISTANT_PROMPT


def _env_flag(name: str, db, key: str, default: str) -> bool:
    # Variáveis de ambiente (.env) têm precedência sobre o banco (dashboard)
    val = os.getenv(name)
    if val is None:
        val = get_config(key, default, db)
    return str(val).strip().lower() in ('1', 'true', 'yes', 'on')


def _resolve_whitelist(db) -> list:
    # WHITELIST no .env (vírgulas) sobrescreve a lista do banco
    env = os.getenv('WHITELIST')
    if env is not None:
        return [n.strip() for n in env.split(',') if n.strip()]
    return _get_whitelist(db)
from security import hash_password, verify_password, encrypt_value, decrypt_value
from schemas import (
    WebhookPayload,
    SendMessageRequest,
    SetupRequest,
    LoginRequest,
    WhitelistUpdate,
    SettingsUpdate,
    AgendamentoUpdate,
    ClienteNomeUpdate,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicializa o banco ao iniciar o servidor
    init_db()
    logger.info('database_initialized')
    yield
    # Fecha o HTTP client ao desligar o servidor
    global _http
    if _http:
        await _http.aclose()


app = FastAPI(lifespan=lifespan)
limiter = Limiter(key_func=get_remote_address, default_limits=["30/minute"])
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
_http = None


async def get_http():
    # Singleton do HTTP client para comunicação com o gateway
    global _http
    if _http is None:
        _http = AsyncClient(
            base_url=GATEWAY_URL,
            timeout=15,
            limits=Limits(max_connections=10, max_keepalive_connections=5),
        )
    return _http


async def send_whatsapp(to: str, text: str):
    # Envia mensagem de texto para o gateway (que entrega no WhatsApp)
    try:
        http = await get_http()
        await http.post('/send', json={'to': to, 'text': text})
    except Exception as e:
        logger.error('send_failed', to=to, error=str(e))


async def get_cliente(telefone: str, db: Session):
    # Busca cliente pelo telefone ou cria um novo com estado inicial 'inicio'
    cliente = db.query(Cliente).filter_by(telefone=telefone).first()
    if not cliente:
        cliente = Cliente(telefone=telefone, estado='inicio', dados={})
        db.add(cliente)
        db.commit()
        db.refresh(cliente)
    return cliente


async def save_conversa(telefone: str, mensagem: str, resposta: str = '', tipo: str = 'texto', db: Session = None):
    # Persiste uma mensagem no histórico. Aceita db opcional (fallback pra sessão própria).
    close = db is None
    if close:
        db = SessionLocal()
    try:
        db.add(Conversa(telefone=telefone, mensagem=mensagem, resposta=resposta, tipo=tipo))
        db.commit()
    finally:
        if close:
            db.close()


async def processar_webhook_async(from_number: str, text: str, msg_type: str, image_base64: str | None = None, audio_base64: str | None = None, mimetype: str | None = None):
    # Processa a mensagem em background, com sessão própria
    db = SessionLocal()
    try:
        # Ignora mensagens de grupos (@g.us) a menos que configurado
        if from_number.endswith('@g.us'):
            group_enabled = _env_flag('GROUP_ENABLED', db, 'group_enabled', '0')
            if not group_enabled:
                logger.info('group_message_ignored', group=from_number)
                return
            logger.info('group_message_processing', group=from_number)

        logger.info('processing_message', from_number=from_number)

        await get_cliente(from_number, db)
        await save_conversa(from_number, text, tipo=msg_type, db=db)

        resposta = None

        # Imagem: processa com visão da IA
        if image_base64:
            logger.info('processing_image_with_vision', from_number=from_number)
            resposta = await ask_ai_with_image(text, image_base64)

        # Áudio: transcreve e pergunta à IA
        elif audio_base64:
            logger.info('processing_audio_transcription', from_number=from_number)
            transcricao = await transcribe_audio(audio_base64, mimetype or 'audio/ogg')
            if transcricao:
                text = transcricao
                await save_conversa(from_number, text, tipo='transcricao', db=db)
                resposta = await ask_ai(text)
            else:
                resposta = 'Desculpe, não consegui entender o áudio. Pode enviar um texto ou tente novamente?'

        # Texto: só responde se começar com "/" (a barra inicial é ignorada)
        else:
            if text.startswith('/'):
                query = text.lstrip('/').strip()
                if query:
                    resposta = await ask_ai(query)
                else:
                    resposta = '🤖 Assistente ativado! Digite sua pergunta após a barra, por exemplo:\n/ qual a capital do Brasil?'
            else:
                logger.info('ignored_message_without_slash', from_number=from_number)

        if resposta is not None:
            await save_conversa(from_number, text, resposta, 'resposta', db=db)
            await send_whatsapp(from_number, resposta)
        logger.info('message_processed', from_number=from_number)
    except Exception as e:
        logger.error('webhook_processing_failed', from_number=from_number, error=str(e))
    finally:
        db.close()


@app.post('/webhook')
@limiter.limit("60/minute")
async def webhook(request: Request, payload: WebhookPayload, background_tasks: BackgroundTasks):
    # Endpoint chamado pelo gateway quando chega uma mensagem nova no WhatsApp.
    # Retorna 202 imediatamente e processa em background para não travar o gateway.
    from_number = payload.from_
    text = payload.text.strip()
    msg_type = payload.type or 'text'

    # Verifica whitelist de forma síncrona (rápido)
    number_only = from_number.split('@')[0] if '@' in from_number else from_number
    db = SessionLocal()
    try:
        whitelist = _resolve_whitelist(db)
        # Normaliza cada entrada da whitelist: remove sufixos @lid / @s.whatsapp.net
        whitelist_normalized = {n.split('@')[0] if '@' in n else n for n in whitelist}
        whitelist_enabled = _env_flag('WHITELIST_ENABLED', db, 'whitelist_enabled', '1')
        if whitelist_enabled and whitelist_normalized and number_only not in whitelist_normalized:
            logger.info('blocked_message', number=number_only, whitelist=whitelist_normalized)
            return {'ok': True, 'blocked': True}
    finally:
        db.close()

    background_tasks.add_task(processar_webhook_async, from_number, text, msg_type, payload.image, payload.audio, payload.mimetype)
    return {'ok': True, 'queued': True}


# ─── Admin / Autenticação ──────────────────────────────────────────
# Sistema simples de token bearer: login gera token SHA-256, armazenado em memória.
# Tokens são voláteis (perdidos ao reiniciar o servidor).

ADMIN_TOKEN = {}


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _generate_token() -> str:
    return secrets.token_hex(32)


def _check_auth(request: Request):
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '') if auth.startswith('Bearer ') else ''
    if not token or _hash_token(token) not in ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail='Unauthorized')
    # CSRF: verifica Referer em requisições mutáveis (POST, PUT, DELETE)
    if request.method in ('POST', 'PUT', 'DELETE', 'PATCH'):
        referer = request.headers.get('Referer', '')
        allowed = ['http://localhost:8000', 'http://127.0.0.1:8000']
        origin = request.headers.get('Origin', '')
        if origin and origin not in allowed:
            raise HTTPException(status_code=403, detail='Forbidden: invalid Origin')
    return True


def _get_admin_password(db: Session = None) -> str:
    return get_config('admin_password', '', db)


def _is_admin_configured(db: Session = None) -> bool:
    return bool(_get_admin_password(db))


def _get_whitelist(db: Session = None) -> set:
    # Lê a whitelist do banco (números separados por vírgula) e retorna como set
    raw = get_config('whitelist', '', db)
    return set(n.strip() for n in raw.split(',') if n.strip()) if raw else set()


@app.get('/api/setup-status')
async def api_setup_status(db: Session = Depends(get_db)):
    # Verifica se o admin e a IA já foram configurados
    return {
        'configured': _is_admin_configured(db),
        'groq_configured': ai_configured(),
    }


@app.post('/api/setup')
async def api_setup(body: SetupRequest, db: Session = Depends(get_db)):
    # Configuração inicial única: cria senha admin (bcrypt) e opcionalmente chave da IA
    if _is_admin_configured(db):
        raise HTTPException(status_code=400, detail='Admin já configurado')
    set_config('admin_password', hash_password(body.password), db)
    if body.groq_api_key:
        set_config('groq_api_key', body.groq_api_key, db)
    if body.groq_model:
        set_config('groq_model', body.groq_model, db)
    if body.groq_base_url:
        set_config('groq_base_url', body.groq_base_url, db)
    logger.info('setup_completed')
    return {'ok': True}


@app.post('/admin/login')
async def admin_login(body: LoginRequest, db: Session = Depends(get_db)):
    # Login: verifica senha com bcrypt, retorna token bearer
    stored = _get_admin_password(db)
    if not stored or not verify_password(body.password, stored):
        raise HTTPException(status_code=401, detail='Senha inválida')
    token = _generate_token()
    ADMIN_TOKEN[_hash_token(token)] = True
    logger.info('admin_logged_in')
    return {'token': token}


@app.get('/admin/')
async def admin_dashboard():
    # Servir dashboard HTML estático
    html_path = Path(__file__).parent / 'static' / 'dashboard.html'
    if not html_path.exists():
        return HTMLResponse('<h1>Dashboard not found</h1>', status_code=404)
    return HTMLResponse(html_path.read_text(encoding='utf-8'))


@app.get('/api/stats')
async def api_stats(request: Request, db: Session = Depends(get_db)):
    _check_auth(request)
    total_clientes = db.query(Cliente).count()
    total_conversas = db.query(Conversa).count()
    total_agendamentos = db.query(Agendamento).count()
    total_propostas = db.query(Proposta).count()
    agendamentos_hoje = db.query(Agendamento).filter(
        Agendamento.data_hora >= datetime.now().replace(hour=0, minute=0, second=0)
    ).count()
    whitelist = _resolve_whitelist(db)
    whitelist_enabled = _env_flag('WHITELIST_ENABLED', db, 'whitelist_enabled', '1')
    return {
        'total_clientes': total_clientes,
        'total_conversas': total_conversas,
        'total_agendamentos': total_agendamentos,
        'total_propostas': total_propostas,
        'agendamentos_hoje': agendamentos_hoje,
        'whitelist_enabled': whitelist_enabled,
        'whitelist_count': len(whitelist) if whitelist_enabled else 0,
        'whitelist_active': whitelist_enabled,
        'groq_configured': ai_configured(),
    }


@app.get('/api/conversas/{telefone}')
async def api_conversas(telefone: str, request: Request, db: Session = Depends(get_db)):
    _check_auth(request)
    conversas = db.query(Conversa).filter_by(telefone=telefone).order_by(Conversa.created_at.asc()).limit(100).all()
    return [
        {
            'id': c.id,
            'mensagem': c.mensagem,
            'resposta': c.resposta,
            'tipo': c.tipo,
            'created_at': c.created_at.isoformat() if c.created_at else None,
        }
        for c in conversas
    ]


@app.put('/api/agendamentos/{agendamento_id}')
async def api_update_agendamento(agendamento_id: int, body: AgendamentoUpdate, request: Request, db: Session = Depends(get_db)):
    _check_auth(request)
    agendamento = db.query(Agendamento).filter_by(id=agendamento_id).first()
    if not agendamento:
        raise HTTPException(status_code=404, detail='Agendamento not found')
    if body.status is not None:
        agendamento.status = body.status
    if body.observacao is not None:
        agendamento.observacao = body.observacao
    db.commit()
    return {'ok': True}


@app.put('/api/clientes/{telefone}/nome')
async def api_update_cliente_nome(telefone: str, body: ClienteNomeUpdate, request: Request, db: Session = Depends(get_db)):
    _check_auth(request)
    cliente = db.query(Cliente).filter_by(telefone=telefone).first()
    if not cliente:
        raise HTTPException(status_code=404, detail='Cliente not found')
    cliente.nome = body.nome
    db.commit()
    return {'ok': True}


@app.get('/api/whitelist')
async def api_get_whitelist(request: Request, db: Session = Depends(get_db)):
    _check_auth(request)
    enabled = _env_flag('WHITELIST_ENABLED', db, 'whitelist_enabled', '1')
    return {
        'enabled': enabled,
        'numbers': sorted(_resolve_whitelist(db)),
    }


@app.put('/api/whitelist')
async def api_put_whitelist(body: WhitelistUpdate, request: Request, db: Session = Depends(get_db)):
    _check_auth(request)
    set_config('whitelist', ','.join(body.numbers), db)
    if body.enabled is not None:
        set_config('whitelist_enabled', '1' if body.enabled else '0', db)
    logger.info('whitelist_updated')
    return {'ok': True}


@app.get('/api/settings')
async def api_get_settings(request: Request, db: Session = Depends(get_db)):
    _check_auth(request)
    return {
        'groq_api_key': get_config('groq_api_key', '', db),
        'groq_model': get_config('groq_model', 'grok-2-1212', db),
        'groq_base_url': get_config('groq_base_url', 'https://api.groq.com/openai/v1', db),
        'group_enabled': _env_flag('GROUP_ENABLED', db, 'group_enabled', '0'),
    }


@app.put('/api/settings')
async def api_put_settings(body: SettingsUpdate, request: Request, db: Session = Depends(get_db)):
    _check_auth(request)
    for key in ('groq_api_key', 'groq_model', 'groq_base_url', 'group_enabled'):
        val = getattr(body, key, None)
        if val is not None:
            set_config(key, val, db)
    logger.info('settings_updated')
    return {'ok': True}


@app.post('/api/send')
async def api_send(body: SendMessageRequest, request: Request, db: Session = Depends(get_db)):
    # Envia mensagem manualmente pelo dashboard admin
    _check_auth(request)
    cliente = await get_cliente(body.to, db)
    await save_conversa(body.to, body.text, f'[Admin] {body.text}', 'admin', db=db)
    await send_whatsapp(body.to, body.text)
    return {'ok': True}


@app.get('/clientes')
async def list_clientes(db: Session = Depends(get_db)):
    # Lista todos os clientes (endpoint público)
    clientes = db.query(Cliente).all()
    return [
        {
            'id': c.id,
            'telefone': c.telefone,
            'nome': c.nome,
            'estado': c.estado,
            'created_at': c.created_at.isoformat() if c.created_at else None,
        }
        for c in clientes
    ]


@app.get('/agendamentos')
async def list_agendamentos(db: Session = Depends(get_db)):
    # Lista todos os agendamentos (endpoint público)
    agendamentos = db.query(Agendamento).order_by(Agendamento.data_hora.desc()).all()
    return [
        {
            'id': a.id,
            'telefone': a.telefone,
            'nome': a.nome,
            'data_hora': a.data_hora.isoformat() if a.data_hora else None,
            'servico': a.servico,
            'status': a.status,
        }
        for a in agendamentos
    ]


@app.get('/propostas')
async def list_propostas(db: Session = Depends(get_db)):
    # Lista todas as propostas de orçamento geradas automaticamente (endpoint público)
    propostas = db.query(Proposta).order_by(Proposta.created_at.desc()).all()
    return [
        {
            'id': p.id,
            'telefone': p.telefone,
            'titulo': p.titulo,
            'descricao': p.descricao,
            'proposta_texto': p.proposta_texto,
            'modelo': p.modelo,
            'created_at': p.created_at.isoformat() if p.created_at else None,
        }
        for p in propostas
    ]


if __name__ == '__main__':
    import uvicorn
    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)
