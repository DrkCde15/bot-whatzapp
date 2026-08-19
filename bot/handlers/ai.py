# Integração com a API Groq (compatível com OpenAI) para respostas inteligentes
import base64
import asyncio
import tempfile
import os
import logging
from openai import AsyncOpenAI
from database import get_config, get_cache_response, set_cache_response

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

_client = None
_cached_key = ''
_cached_url = ''

FALLBACK_MODELS = [
    'openai/gpt-oss-20b',
]

VISION_MODELS = [
    'llama-3.2-11b-vision-preview',
    'llava-v1.5-7b',
]

FRIENDLY_ERROR = (
    "Desculpe, o atendimento por IA está temporariamente sobrecarregado. "
    "Tente novamente em alguns minutos ou digite *0* para falar com um atendente."
)


async def _get_client():
    global _client, _cached_key, _cached_url
    # Variáveis de ambiente (.env) têm precedência sobre o banco (dashboard)
    key = (os.getenv('GROQ_API_KEY') or get_config('groq_api_key', '')).strip()
    url = (os.getenv('GROQ_BASE_URL') or get_config('groq_base_url', 'https://api.groq.com/openai/v1')).strip()
    if key != _cached_key or url != _cached_url:
        _client = AsyncOpenAI(api_key=key, base_url=url, timeout=30, max_retries=1) if key else None
        _cached_key = key
        _cached_url = url
    return _client


async def get_model() -> str:
    return (os.getenv('GROQ_MODEL') or get_config('groq_model', 'openai/gpt-oss-120b')).strip()


def is_configured() -> bool:
    return bool(get_config('groq_api_key', ''))


def _normalize(text: str) -> str:
    return text.strip().lower()

ASSISTANT_PROMPT = """Você é um assistente pessoal útil e conversacional, acionado quando o usuário envia uma mensagem começando com "/".

REGRAS GERAIS:
- Responda em português brasileiro.
- Seja direto, claro e objetivo.
- Mantenha respostas curtas (máximo 3 parágrafos).
- Use formatação WhatsApp (*negrito* para ênfase).
- Ajude com qualquer dúvida geral: perguntas, explicações, cálculos, resumos, traduções, ideias e tarefas do dia a dia.
- Se não souber ou a pergunta for ambígua, peça esclarecimento de forma educada.
- Não invente factos; se tiver dúvida, diga que não tem certeza."""


_whisper_model = None
_whisper_model_lock = asyncio.Lock()


def _get_whisper_model():
    # Singleton do modelo faster-whisper (carregado uma vez em memória)
    global _whisper_model
    if _whisper_model is None:
        from faster_whisper import WhisperModel
        model_size = (os.getenv('WHISPER_MODEL') or get_config('whisper_model', 'base')).strip()
        try:
            _whisper_model = WhisperModel(model_size, device='cpu', compute_type='int8')
        except Exception:
            _whisper_model = WhisperModel('tiny', device='cpu', compute_type='int8')
    return _whisper_model


def _transcribe_sync(audio_bytes: bytes, ext: str) -> str | None:
    # Executa transcrição síncrona (bloqueante) em thread separada
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=f'.{ext}', delete=False) as f:
            f.write(audio_bytes)
            tmp_path = f.name

        model = _get_whisper_model()
        segments, _ = model.transcribe(tmp_path, language='pt', beam_size=5)
        return ''.join(segment.text for segment in segments).strip()
    except Exception as e:
        logger.error('transcription_failed', error=str(e))
        return None
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)


async def transcribe_audio(audio_base64: str, mimetype: str = 'audio/ogg') -> str | None:
    # Transcreve áudio usando faster-whisper (roda em thread separada pra não travar o event loop)
    ext = mimetype.split('/')[-1]
    ext = ext.replace('x-wav', 'wav').replace('x-m4a', 'm4a').replace('x-ms-wma', 'wma')

    try:
        audio_bytes = base64.b64decode(audio_base64)
    except Exception as e:
        logger.error('base64_decode_failed', error=str(e))
        return None

    async with _whisper_model_lock:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, _transcribe_sync, audio_bytes, ext)


async def ask_ai(message: str, history: list = None, system_prompt: str | None = None) -> str:
    # Verifica cache primeiro (apenas para mensagens sem histórico e sem prompt customizado)
    if not history and system_prompt is None:
        cached = get_cache_response(message)
        if cached:
            return cached

    client = await _get_client()
    if not client:
        return FRIENDLY_ERROR

    messages = [{"role": "system", "content": system_prompt or ASSISTANT_PROMPT}]

    if history:
        for h in history[-10:]:
            messages.append({"role": "user", "content": h.get("user", "")})
            if h.get("assistant"):
                messages.append({"role": "assistant", "content": h["assistant"]})

    messages.append({"role": "user", "content": message})

    models_to_try = [await get_model()] + [m for m in FALLBACK_MODELS if m != await get_model()]
    last_error = None

    for model in models_to_try:
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=300,
                temperature=0.7,
            )
            reply = response.choices[0].message.content.strip()
            # Cacheia respostas de perguntas sem histórico
            if not history:
                set_cache_response(message, reply, model=model)
            return reply
        except Exception as e:
            last_error = e
            # Se for erro de autenticação (401), não adianta tentar outro modelo
            if hasattr(e, 'status_code') and e.status_code == 401:
                logger.error('ai_auth_failed', error=str(e))
                break
            continue

    # Todas as tentativas falharam
    logger.error('ai_all_models_failed', error=str(last_error))
    return FRIENDLY_ERROR


async def ask_ai_with_image(message: str, image_base64: str) -> str:
    # Envia imagem + texto para um modelo vision da Groq
    client = await _get_client()
    if not client:
        return FRIENDLY_ERROR

    prompt = message.strip() or 'Descreva esta imagem e responda o cliente adequadamente.'

    content = [
        {'type': 'text', 'text': prompt},
        {'type': 'image_url', 'image_url': {'url': f'data:image/jpeg;base64,{image_base64}'}},
    ]

    messages = [
        {'role': 'system', 'content': ASSISTANT_PROMPT},
        {'role': 'user', 'content': content},
    ]

    vision_primary = (os.getenv('VISION_MODEL') or VISION_MODELS[0]).strip()
    models_to_try = [vision_primary] + [m for m in VISION_MODELS if m != vision_primary]
    last_error = None

    for model in models_to_try:
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=300,
                temperature=0.7,
            )
            reply = response.choices[0].message.content.strip()
            return reply
        except Exception as e:
            last_error = e
            if hasattr(e, 'status_code') and e.status_code == 401:
                break
            continue

    return FRIENDLY_ERROR
