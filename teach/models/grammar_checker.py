import time

from google import genai
from google.genai import types

from teach.models.key_store import KeyStore


class GrammarChecker:
    """Analisa frases em inglês (ou traduz de português) usando o SDK oficial google-genai (BYOK)."""

    MODELS = ("gemini-4-hydrogen", "gemini-3.8-flash", "gemini-3.5-flash-lite")

    def __init__(self, language="en-US", key_store: KeyStore | None = None):
        self.language = language
        self._key_store = key_store or KeyStore()
        self._client = None
        self._cached_key = ""

    def set_api_key(self, api_key: str) -> None:
        self._key_store.save_api_key(api_key)

    def has_api_key(self) -> bool:
        return self._key_store.has_api_key()

    def check(self, text: str) -> dict:
        api_key = self._key_store.load_api_key()
        if not api_key:
            return {
                "status": "no_key",
                "message": (
                    "Modo básico ativo (sem chave Gemini). "
                    "Clique em 🔑 no topo para inserir sua chave gratuita e ativar a correção inteligente."
                ),
            }

        if self._client is None or self._cached_key != api_key:
            self._client = genai.Client(api_key=api_key)
            self._cached_key = api_key
        client = self._client
        config = types.GenerateContentConfig(
            system_instruction=(
                "Você é um tutor amigável de inglês conversando com um aluno brasileiro.\n"
                "Regras:\n"
                "1. Mantenha uma conversa natural e responda ao que o usuário disse (não apenas corrija).\n"
                "2. Alterne entre inglês e português conforme o usuário escrever: se ele falar em português "
                "ou misturar os idiomas (\"no speak ingles\"), acolha em português, ensine como dizer aquilo "
                "em inglês de forma natural e continue o papo.\n"
                "3. Se o usuário escrever em inglês com algum erro, corrija de forma rápida e gentil em "
                "português e logo em seguida responda à conversa em inglês (fazendo uma pergunta para manter o diálogo ativo).\n"
                "4. Seja curto e direto, como em uma conversa de chat."
            ),
            max_output_tokens=500,
            temperature=0.7,
            thinking_config=types.ThinkingConfig(thinking_budget=0),
        )

        last_error = None
        for model in self.MODELS:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=text,
                    config=config,
                )
                reply = (response.text or "").strip()
                if not reply:
                    raise ValueError("Resposta vazia retornada pelo modelo.")
                return {"status": "ok", "reply": reply}
            except Exception as e:
                err = str(e)
                if any(
                    code in err
                    for code in ("404", "429", "500", "502", "503", "504", "RESOURCE_EXHAUSTED", "Resposta vazia")
                ):
                    last_error = err
                    time.sleep(0.5)
                    continue
                if any(code in err for code in ("400", "401", "403", "API_KEY_INVALID")):
                    return {
                        "status": "error",
                        "message": "Chave Gemini inválida ou sem permissão.",
                    }
                return {"status": "error", "message": f"Falha na API: {err}"}

        return {"status": "error", "message": f"Modelo indisponível na API: {last_error}"}

    @staticmethod
    def build_feedback(result) -> str:
        if not isinstance(result, dict):
            return "Assistente: ✅ Frase recebida!\n\n"

        status = result.get("status")
        if status == "ok":
            reply = result.get("reply", "").strip()
            if not reply:
                return ""
            return f"Assistente: {reply}\n\n"

        return f"Assistente: ⚠️ {result.get('message', 'Não foi possível analisar.')}\n\n"
