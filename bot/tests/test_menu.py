import pytest
from handlers.ai import ASSISTANT_PROMPT


class FakeDB:
    def __init__(self):
        self.added = []

    def add(self, obj):
        self.added.append(obj)

    def commit(self):
        pass

    def query(self, *args):
        return FakeQuery()

    def refresh(self, obj):
        pass

    def close(self):
        pass


class FakeQuery:
    def filter_by(self, **kwargs):
        return self

    def first(self):
        return None


class Captured:
    ai_text = None
    ai_prompt = None
    image_text = None
    audio_text = None
    sent = []


async def fake_ask_ai(message, history=None, system_prompt=None):
    Captured.ai_text = message
    Captured.ai_prompt = system_prompt
    return 'RESPOSTA_IA'


async def fake_ask_ai_with_image(message, image_base64):
    Captured.image_text = message
    return 'RESPOSTA_VISAO'


async def fake_transcribe(audio_base64, mimetype):
    Captured.audio_text = audio_base64
    return 'TEXTO_TRANSCRITO'


async def fake_send(telefone, texto):
    Captured.sent.append((telefone, texto))


@pytest.fixture(autouse=True)
def patch_all(monkeypatch):
    Captured.ai_text = None
    Captured.ai_prompt = None
    Captured.image_text = None
    Captured.audio_text = None
    Captured.sent = []
    monkeypatch.setattr('main.SessionLocal', lambda: FakeDB())
    monkeypatch.setattr('main.ask_ai', fake_ask_ai)
    monkeypatch.setattr('main.ask_ai_with_image', fake_ask_ai_with_image)
    monkeypatch.setattr('main.transcribe_audio', fake_transcribe)
    monkeypatch.setattr('main.send_whatsapp', fake_send)


@pytest.mark.asyncio
async def test_texto_com_barra_vai_para_assistente():
    from main import processar_webhook_async

    await processar_webhook_async('5511999998888@s.whatsapp.net', '/qual a capital do Brasil?', 'text')

    assert Captured.ai_text == 'qual a capital do Brasil?'
    assert Captured.ai_prompt is None
    assert Captured.sent[-1][1] == 'RESPOSTA_IA'


@pytest.mark.asyncio
async def test_texto_sem_barra_nao_responde():
    from main import processar_webhook_async

    await processar_webhook_async('5511999998888@s.whatsapp.net', 'qual a capital do Brasil?', 'text')

    # Sem a barra "/", o bot não envia resposta nem chama a IA
    assert Captured.ai_text is None
    assert Captured.sent == []


@pytest.mark.asyncio
async def test_barra_inicial_e_ignada():
    from main import processar_webhook_async

    await processar_webhook_async('5511999998888@s.whatsapp.net', '/me fale qual a capital do Brasil', 'text')

    assert Captured.ai_text == 'me fale qual a capital do Brasil'
    assert Captured.ai_prompt is None


@pytest.mark.asyncio
async def test_mensagem_vazia_so_barra_retorna_ajuda():
    from main import processar_webhook_async

    await processar_webhook_async('5511999998888@s.whatsapp.net', '/', 'text')

    assert Captured.ai_text is None
    assert 'Assistente ativado' in Captured.sent[-1][1]


@pytest.mark.asyncio
async def test_imagem_vai_para_visao():
    from main import processar_webhook_async

    await processar_webhook_async('5511999998888@s.whatsapp.net', 'o que tem nessa foto?', 'image', image_base64='IMAGEM_BASE64')

    assert Captured.image_text == 'o que tem nessa foto?'
    assert Captured.sent[-1][1] == 'RESPOSTA_VISAO'


@pytest.mark.asyncio
async def test_audio_transcreve_e_pergunta_a_ia():
    from main import processar_webhook_async

    await processar_webhook_async('5511999998888@s.whatsapp.net', '', 'audio', audio_base64='AUDIO_BASE64', mimetype='audio/ogg')

    assert Captured.audio_text == 'AUDIO_BASE64'
    assert Captured.ai_text == 'TEXTO_TRANSCRITO'
    assert Captured.ai_prompt is None
