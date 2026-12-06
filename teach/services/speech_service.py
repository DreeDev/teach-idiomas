import pygame
from gtts import gTTS

from teach.config import AUDIO_PATH


class SpeechService:
    def __init__(self, audio_path=AUDIO_PATH):
        self._audio_path = str(audio_path)
        pygame.mixer.init()

    def speak(self, text):
        if not text:
            return

        pygame.mixer.music.stop()
        pygame.mixer.quit()

        gTTS(text=text, lang='en', tld='com').save(self._audio_path)

        pygame.mixer.init()
        pygame.mixer.music.load(self._audio_path)
        pygame.mixer.music.play()
