import threading
import pygame

class AlertEngine:
    def __init__(self, sound_file="alert.mp3"):
        pygame.mixer.init()
        self.sound = sound_file
        self.playing = False

    def trigger(self):
        if not self.playing:
            self.playing = True
            threading.Thread(target=self._play, daemon=True).start()

    def _play(self):
        pygame.mixer.music.load(self.sound)
        pygame.mixer.music.play(-1)

    def stop(self):
        pygame.mixer.music.stop()
        self.playing = False
