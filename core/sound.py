"""Procedural numpy sound generator with volume, mute, and ambient toggle support."""

from typing import Dict, Optional
import numpy as np
import pygame

from core.settings import SettingsManager


class SoundManager:
    """Synthesizes clean UI/feedback tones once via numpy and caches pygame Sounds."""

    SAMPLE_RATE = 44100

    def __init__(self, settings: SettingsManager) -> None:
        self.settings = settings
        self.enabled = False
        self._sounds: Dict[str, pygame.mixer.Sound] = {}
        self._ambient_channel: Optional[pygame.mixer.Channel] = None
        self._init_mixer()

    def _init_mixer(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(
                    frequency=self.SAMPLE_RATE, size=-16, channels=2, buffer=512
                )
            self.enabled = True
            self._build_sounds()
            self.sync_settings()
        except Exception:
            self.enabled = False

    def _make_tone(
        self,
        freqs,
        durations,
        wave: str = "sine",
        gain: float = 0.25,
    ) -> Optional[pygame.mixer.Sound]:
        if not self.enabled:
            return None
        try:
            segments = []
            for freq, dur in zip(freqs, durations):
                n_samples = max(1, int(self.SAMPLE_RATE * dur))
                t = np.linspace(0.0, dur, n_samples, endpoint=False)
                if freq <= 0:
                    sig = np.zeros(n_samples, dtype=np.float32)
                elif wave == "triangle":
                    sig = 2.0 * np.abs(2.0 * (t * freq - np.floor(t * freq + 0.5))) - 1.0
                else:
                    sig = np.sin(2.0 * np.pi * freq * t)

                # Smooth attack & decay envelope to prevent clicks
                attack = min(n_samples // 4, int(self.SAMPLE_RATE * 0.008))
                release = min(n_samples // 2, int(self.SAMPLE_RATE * 0.035))
                env = np.ones(n_samples, dtype=np.float32)
                if attack > 0:
                    env[:attack] = np.linspace(0.0, 1.0, attack)
                if release > 0:
                    env[-release:] = np.linspace(1.0, 0.0, release)

                segments.append(sig * env * gain)

            mono = np.concatenate(segments)
            pcm = np.clip(mono * 32767.0, -32768, 32767).astype(np.int16)
            stereo = np.column_stack((pcm, pcm))
            return pygame.sndarray.make_sound(stereo)
        except Exception:
            return None

    def _build_sounds(self) -> None:
        self._sounds["click"] = self._make_tone([620], [0.045], wave="sine", gain=0.18)
        self._sounds["hover"] = self._make_tone([440], [0.025], wave="sine", gain=0.07)
        self._sounds["toggle"] = self._make_tone(
            [520, 740], [0.035, 0.045], wave="sine", gain=0.16
        )
        self._sounds["correct"] = self._make_tone(
            [523.25, 659.25, 783.99], [0.065, 0.065, 0.11], wave="sine", gain=0.22
        )
        self._sounds["wrong"] = self._make_tone(
            [240, 185], [0.09, 0.14], wave="triangle", gain=0.22
        )
        self._sounds["complete"] = self._make_tone(
            [523.25, 659.25, 783.99, 1046.50],
            [0.08, 0.08, 0.09, 0.22],
            wave="sine",
            gain=0.25,
        )
        # Gentle low-volume focus hum loop
        self._sounds["ambient"] = self._make_tone(
            [110.0, 164.81, 146.83, 130.81],
            [1.2, 1.2, 1.2, 1.2],
            wave="sine",
            gain=0.045,
        )

    def sync_settings(self) -> None:
        """Apply current volume, sound mute, and ambient music toggle."""
        if not self.enabled:
            return
        vol = float(self.settings.get("volume", 0.75))
        sound_on = bool(self.settings.get("sound", True))
        music_on = bool(self.settings.get("music", True))

        for name, snd in self._sounds.items():
            if snd is None:
                continue
            if name == "ambient":
                snd.set_volume(vol * 0.5 if music_on else 0.0)
            else:
                snd.set_volume(vol if sound_on else 0.0)

        ambient = self._sounds.get("ambient")
        if ambient is not None:
            if music_on and vol > 0.0:
                if self._ambient_channel is None or not self._ambient_channel.get_busy():
                    self._ambient_channel = ambient.play(loops=-1)
            else:
                if self._ambient_channel is not None:
                    self._ambient_channel.stop()
                    self._ambient_channel = None

    def play(self, name: str) -> None:
        if not self.enabled or not self.settings.get("sound", True):
            return
        snd = self._sounds.get(name)
        if snd is not None:
            try:
                snd.set_volume(float(self.settings.get("volume", 0.75)))
                snd.play()
            except Exception:
                pass