# Changelog

Todas as mudanças notáveis deste projeto serão documentadas neste arquivo.

## [1.0.0] - 2026-12-05

### Adicionado
- Interface gráfica mobile-first em Tkinter (`MainView`) com tela de seleção de idioma e chat conversacional.
- Suporte a **BYOK (Bring Your Own Key)** com armazenamento local criptografado via DPAPI do Windows (`KeyStore`).
- Integração com o SDK oficial `google-genai` (`GrammarChecker` e `GeminiService`) com `system_instruction` de tutor amigável e `thinking_budget=0`.
- Fallback automático entre modelos (`gemini-4-hydrogen`, `gemini-3.8-flash`, `gemini-3.5-flash-lite`) em caso de sobrecarga (`503`/`429`/`404`).
- Reprodução de áudio da pronúncia do usuário (`SpeechService` com `gTTS` + `pygame`) diretamente na bolha do usuário.
- Indicador animado `"Teach AI está digitando..."` e execução de requisições em segundo plano (`threading.Thread`) para não travar a interface.
- Ícone personalizado (`assets/icon.ico`) e estrutura escalável de idiomas em `teach/config.py`.
- Documentação inicial (`README.md`, `requirements.txt`, `.gitignore`, `LICENSE`).

### Removido
- Dependência do `language_tool_python` e necessidade de Java (JVM) local.
