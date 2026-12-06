from pathlib import Path
import tempfile

PROJECT_ROOT = Path(__file__).resolve().parent.parent

AUDIO_PATH = Path(tempfile.gettempdir()) / "teach_idiomas_speech.mp3"
ICON_PATH = PROJECT_ROOT / "assets" / "icon.ico"

WINDOW_TITLE = "Teach Idiomas"
WINDOW_GEOMETRY = "420x400"

THEME = {
    "bg": "#F8FAFC",
    "surface": "#FFFFFF",
    "border": "#E2E8F0",
    "primary": "#4F46E5",
    "primary_hover": "#4338CA",
    "primary_light": "#EEF2FF",
    "secondary": "#10B981",
    "secondary_light": "#D1FAE5",
    "secondary_text": "#065F46",
    "warning_bg": "#FEF3C7",
    "warning_border": "#F59E0B",
    "warning_text": "#92400E",
    "text": "#0F172A",
    "text_muted": "#64748B",
}

# Registro centralizado de idiomas para facilitar a escalabilidade.
# Para adicionar um novo idioma, basta incluir um novo dicionário nesta lista.
SUPPORTED_LANGUAGES = [
    {
        "code": "en",
        "short": "US",
        "name": "Inglês",
        "placeholder": "Escreva sua mensagem em inglês...",
        "welcome": "Hi! 👋 How was your day? Tell me something you did.",
    },
    # Exemplo para adicionar novos idiomas facilmente:
    # {
    #     "code": "es",
    #     "short": "ES",
    #     "name": "Espanhol",
    #     "placeholder": "Escreva sua mensagem em espanhol...",
    #     "welcome": "¡Hola! 👋 ¿Cómo estuvo tu día? Cuéntame algo que hiciste.",
    # },
]
