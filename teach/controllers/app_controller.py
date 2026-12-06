import threading
from tkinter import messagebox


class AppController:
    def __init__(self, view, session, speech):
        self.view = view
        self.session = session
        self.speech = speech

        self.view.bind_handlers(
            on_send=self.send_message,
            on_speak=self.speak_last_text,
            on_clear=self.clear_chat,
            on_save_key=self.save_api_key,
        )
        self.view.append(self.session.welcome_message)

    def send_message(self):
        text = self.view.get_input()
        if not text:
            return

        self.view.append(f"Você: {text}\n")
        self.view.clear_input()
        self.view.show_typing()

        def worker():
            _, feedback = self.session.submit(text)
            self.view.root.after(0, lambda: self._on_feedback_ready(feedback))

        threading.Thread(target=worker, daemon=True).start()

    def _on_feedback_ready(self, feedback):
        self.view.hide_typing()
        self.view.append(feedback)
        self.view.scroll_to_end()

    def speak_last_text(self, text=None):
        target_text = text if text is not None else self.view.get_input()
        if not target_text:
            return

        try:
            self.speech.speak(target_text)
        except Exception as e:
            messagebox.showerror("Erro de Áudio", f"Não foi possível reproduzir o som:\n{e}")

    def clear_chat(self):
        self.view.clear_history()
        self.view.append(self.session.clear())

    def save_api_key(self, api_key: str):
        self.session._grammar_checker.set_api_key(api_key)
