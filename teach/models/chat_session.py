WELCOME_MESSAGE = (
    "Sistema: Bem-vindo ao seu chat de treino de inglês! "
    "Digite uma frase abaixo para conversar ou testar.\n\n"
)

CLEARED_MESSAGE = "Sistema: Conversa limpa.\n\n"


class ChatSession:
    def __init__(self, grammar_checker):
        self._grammar_checker = grammar_checker
        self.messages = []

    @property
    def welcome_message(self):
        return WELCOME_MESSAGE

    @property
    def cleared_message(self):
        return CLEARED_MESSAGE

    def submit(self, text):
        self.messages.append(("user", text))
        feedback = self._grammar_checker.build_feedback(
            self._grammar_checker.check(text)
        )
        self.messages.append(("assistant", feedback))
        return f"Você: {text}\n", feedback

    def clear(self):
        self.messages.clear()
        return self.cleared_message
