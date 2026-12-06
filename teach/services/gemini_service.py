import time

from google import genai
from google.genai import types


class GeminiService:
    """Serviço dedicado para chamadas ao SDK oficial google-genai."""

    MODELS = ("gemini-4-hydrogen", "gemini-3.8-flash", "gemini-3.5-flash-lite")

    def __init__(self, system_instruction: str | None = None, temperature: float = 0.7):
        self.system_instruction = system_instruction or (
            "Você é um tutor amigável de inglês conversando com um aluno brasileiro.\n"
            "Regras:\n"
            "1. Mantenha uma conversa natural e responda ao que o usuário disse (não apenas corrija).\n"
            "2. Alterne entre inglês e português conforme o usuário escrever: se ele falar em português "
            "ou misturar os idiomas (\"no speak ingles\"), acolha em português, ensine como dizer aquilo "
            "em inglês de forma natural e continue o papo.\n"
            "3. Se o usuário escrever em inglês com algum erro, corrija de forma rápida e gentil em "
            "português e logo em seguida responda à conversa em inglês (fazendo uma pergunta para manter o diálogo ativo).\n"
            "4. Seja curto e direto, como em uma conversa de chat."
        )
        self.temperature = temperature

    def generate(self, api_key: str, text: str) -> str:
        client = genai.Client(api_key=api_key)
        config = types.GenerateContentConfig(
            system_instruction=self.system_instruction,
            max_output_tokens=500,
            temperature=self.temperature,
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
                return reply
            except Exception as e:
                err = str(e)
                if any(
                    code in err
                    for code in ("404", "429", "500", "502", "503", "504", "RESOURCE_EXHAUSTED", "Resposta vazia")
                ):
                    last_error = err
                    time.sleep(0.5)
                    continue
                raise

        raise RuntimeError(f"Modelo indisponível na API: {last_error}")
