# Teach Idiomas

Aplicativo desktop em Python (Tkinter) para prática de inglês com tutor de IA em tempo real, correção conversacional e reprodução de áudio da pronúncia do usuário.

## Funcionalidades

- **Tutor Conversacional (IA):** Mantém diálogo natural em inglês e português, corrigindo erros de forma gentil e dando continuidade à conversa.
- **BYOK (Bring Your Own Key):** Cada usuário insere sua própria chave gratuita da API Gemini (`🔑`), armazenada localmente e criptografada via **DPAPI** do Windows (`~/.teach_idiomas/config.json`).
- **Áudio da Pronúncia:** Botão **🔊 Ouvir** nas mensagens do usuário usando `gTTS` + `pygame`.
- **Interface Mobile-First:** Tela de seleção de idioma (escalável via `SUPPORTED_LANGUAGES` em `teach/config.py`) e chat com indicador animado de digitação.
- **Fallback Automático de Modelos:** Alterna automaticamente entre `gemini-4-hydrogen`, `gemini-3.8-flash` e `gemini-3.5-flash-lite` em caso de sobrecarga (`503`/`429`/`404`).

## Estrutura do Projeto (MVC)

```text
├── app.py                      # Ponto de entrada da aplicação
├── assets/
│   ├── icon.png
│   └── icon.ico                # Ícone da janela e do executável
├── teach/
│   ├── bootstrap.py            # Inicialização de recursos (NLTK)
│   ├── config.py               # Configurações, tema e idiomas suportados
│   ├── controllers/
│   │   └── app_controller.py   # Controle de fluxo e threads em segundo plano
│   ├── models/
│   │   ├── chat_session.py     # Sessão e histórico de mensagens
│   │   ├── grammar_checker.py  # Integração com google-genai e fallback
│   │   └── key_store.py        # Armazenamento criptografado da API key (DPAPI)
│   ├── services/
│   │   ├── gemini_service.py   # Serviço dedicado ao SDK google-genai
│   │   └── speech_service.py   # Síntese e reprodução de áudio (gTTS + pygame)
│   └── views/
│       └── main_view.py        # Interface gráfica Tkinter
└── requirements.txt
```

## Como Executar

1. Ative o ambiente virtual e instale as dependências:
```powershell
.\venv\Scripts\activate
pip install -r requirements.txt
```

2. Execute o aplicativo:
```powershell
python app.py
```

3. Na primeira execução, clique em **🔑 Configurar chave Gemini (BYOK)** e cole sua chave gratuita gerada no Google AI Studio.

## Como Empacotar (.exe)

Para gerar um executável único para Windows (sem incluir sua chave pessoal):

```powershell
pip install pyinstaller
pyinstaller --onefile --windowed --name "TeachIdiomas" --icon="assets/icon.ico" --add-data "assets;assets" app.py
```

O executável será gerado em `dist\TeachIdiomas.exe`.
