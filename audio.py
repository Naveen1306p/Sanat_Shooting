"""Small synthesized sound library; no external asset files are required."""

import io
import math
import struct
import wave

import pygame


class Audio:
    def __init__(self):
        self.enabled = False
        self.music_volume = 0.22
        self.sfx_volume = 0.55
        self.sounds = {}
        self.music = None
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.enabled = True
            self.sounds = {name: self._tone(*args) for name, args in {
                "pistol": (520, 0.08), "shotgun": (190, 0.16), "rifle": (680, 0.045),
                "laser": (930, 0.13), "energy": (360, 0.2), "pickup": (880, 0.12),
                "hurt": (135, 0.17), "door": (280, 0.25), "enemy": (410, 0.1),
                "enemy_fire": (260, 0.09), "step": (115, 0.055),
                "victory": (1050, 0.55), "boss": (82, 0.45),
            }.items()}
            self.boss_mode = False
            self.music = self._music_loop()
            self.music.set_volume(self.music_volume)
        except pygame.error:
            self.enabled = False

    @staticmethod
    def _wave_bytes(frequency, duration, volume=0.24, sweep=0):
        rate = 22050
        frames = bytearray()
        count = int(rate * duration)
        for i in range(count):
            progress = i / max(1, count)
            envelope = min(1, i / (rate * 0.012)) * (1 - progress) ** 1.25
            freq = frequency + sweep * progress
            sample = math.sin(2 * math.pi * freq * i / rate) * volume * envelope
            frames.extend(struct.pack("<h", int(max(-1, min(1, sample)) * 32767)))
        return rate, bytes(frames)

    @classmethod
    def _tone(cls, frequency, duration):
        rate, samples = cls._wave_bytes(frequency, duration, sweep=-frequency * 0.28)
        return pygame.mixer.Sound(buffer=samples)

    @classmethod
    def _music_loop(cls, boss=False):
        rate = 22050
        duration = 8.0 if not boss else 6.0
        frames = bytearray()
        notes = ((55, 65.4, 73.4, 82.4, 73.4, 65.4, 61.7, 73.4) if not boss
                 else (49, 49, 58.3, 49, 65.4, 49, 58.3, 55))
        for i in range(int(rate * duration)):
            t = i / rate
            beat = int(t * (2.0 if not boss else 2.7)) % len(notes)
            note = notes[beat]
            pulse = 0.5 + 0.5 * math.sin(t * math.pi * (0.5 if not boss else 1.35))
            sample = (math.sin(2 * math.pi * note * t) * 0.055 +
                      math.sin(2 * math.pi * note * (2.01 if not boss else 2.12) * t) * 0.018) * pulse
            if boss:
                sample += math.sin(2 * math.pi * (note * 1.5) * t) * 0.012
            frames.extend(struct.pack("<h", int(sample * 32767)))
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(rate)
            file.writeframes(bytes(frames))
        buffer.seek(0)
        pygame.mixer.music.load(buffer)
        pygame.mixer.music.play(-1)
        return pygame.mixer.music

    def set_boss_mode(self, active):
        if self.enabled and bool(active) != self.boss_mode:
            self.boss_mode = bool(active)
            self.music = self._music_loop(self.boss_mode)
            self.music.set_volume(self.music_volume)

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].set_volume(self.sfx_volume)
            self.sounds[name].play()

    def set_music_volume(self, value):
        self.music_volume = max(0, min(1, value))
        if self.enabled:
            pygame.mixer.music.set_volume(self.music_volume)

    def set_sfx_volume(self, value):
        self.sfx_volume = max(0, min(1, value))
