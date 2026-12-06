import tkinter as tk

from teach.bootstrap import setup_nltk
from teach.controllers import AppController
from teach.models import ChatSession, GrammarChecker
from teach.services import SpeechService
from teach.views import MainView


def create_app():
    setup_nltk()

    root = tk.Tk()
    view = MainView(root)
    session = ChatSession(GrammarChecker())
    speech = SpeechService()
    AppController(view, session, speech)
    return root


def main():
    create_app().mainloop()


if __name__ == "__main__":
    main()
