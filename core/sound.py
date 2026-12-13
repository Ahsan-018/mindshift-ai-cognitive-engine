"""Procedural numpy sound generator with volume, mute, and ambient toggle support."""

from typing import Dict, Optional
import numpy as np
import pygame

from core.settings import SettingsManager


class SoundManager:
    """Synthesizes crisp game SFX and a clear, engaging ambient loop via numpy."""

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

    def _lowpass(self, sig: np.ndarray, alpha: float = 0.11) -> np.ndarray:
        """Smooth low-pass filter to keep tones clear and free of harshness."""
        out = np.empty_like(sig, dtype=np.float32)
        y = 0.0
        for i in range(len(sig)):
            y = y + alpha * (float(sig[i]) - y)
            out[i] = y
        return out

    def _wave_sample(self, freq: float, t: np.ndarray, wave: str = "sine") -> np.ndarray:
        if freq <= 0:
            return np.zeros_like(t, dtype=np.float32)
        if wave == "triangle":
            return (2.0 * np.abs(2.0 * (t * freq - np.floor(t * freq + 0.5))) - 1.0).astype(
                np.float32
            )
        if wave == "marimba":
            # Clean wooden/bell transient + pure fundamental for clear game melody
            n = len(t)
            trans_env = np.exp(-14.0 * np.linspace(0.0, 1.0, n, endpoint=False)).astype(
                np.float32
            )
            return (
                0.76 * np.sin(2.0 * np.pi * freq * t)
                + 0.24 * np.sin(2.0 * np.pi * (freq * 3.0) * t) * trans_env
            ).astype(np.float32)
        if wave == "bass":
            raw = 0.80 * np.sin(2.0 * np.pi * freq * t) + 0.20 * np.sin(
                2.0 * np.pi * (freq * 2.0) * t
            )
            return self._lowpass(raw.astype(np.float32), alpha=0.075)
        return np.sin(2.0 * np.pi * freq * t).astype(np.float32)

    def _make_tone(
        self,
        freqs,
        durations,
        wave: str = "sine",
        gain: float = 0.25,
        decay_curve: float = 1.0,
    ) -> Optional[pygame.mixer.Sound]:
        if not self.enabled:
            return None
        try:
            segments = []
            for freq, dur in zip(freqs, durations):
                n_samples = max(1, int(self.SAMPLE_RATE * dur))
                t = np.linspace(0.0, dur, n_samples, endpoint=False)
                sig = self._wave_sample(freq, t, wave=wave)

                attack = min(n_samples // 3, int(self.SAMPLE_RATE * 0.006))
                release = min(n_samples // 2, int(self.SAMPLE_RATE * 0.04))
                env = np.ones(n_samples, dtype=np.float32)
                if attack > 0:
                    env[:attack] = np.linspace(0.0, 1.0, attack)
                if release > 0:
                    env[-release:] = np.linspace(1.0, 0.0, release)

                if decay_curve != 1.0 and n_samples > 1:
                    fall = np.power(
                        np.linspace(1.0, 0.2, n_samples, dtype=np.float32), decay_curve
                    )
                    env = env * fall

                segments.append(sig * env * gain)

            mono = np.concatenate(segments)
            pcm = np.clip(mono * 32767.0, -32768, 32767).astype(np.int16)
            stereo = np.column_stack((pcm, pcm))
            return pygame.sndarray.make_sound(stereo)
        except Exception:
            return None

    def _make_ambient_loop(self) -> Optional[pygame.mixer.Sound]:
        """Generates a crisp marimba-pulse + warm pad soundtrack (Em7 -> Cmaj7 -> G6 -> Dadd9)."""
        if not self.enabled:
            return None
        try:
            bars_spec = [
                # Em7
                {
                    "bass": [82.41, 164.81],
                    "pad": (164.81, 246.94, 392.00),
                    "notes": [493.88, 392.00, 329.63, 392.00, 493.88, 587.33, 493.88, 392.00],
                },
                # Cmaj7
                {
                    "bass": [65.41, 130.81],
                    "pad": (130.81, 196.00, 329.63),
                    "notes": [493.88, 392.00, 329.63, 392.00, 493.88, 659.25, 587.33, 493.88],
                },
                # G6
                {
                    "bass": [98.00, 196.00],
                    "pad": (196.00, 293.66, 440.00),
                    "notes": [440.00, 392.00, 293.66, 392.00, 440.00, 587.33, 493.88, 440.00],
                },
                # Dadd9
                {
                    "bass": [73.42, 146.83],
                    "pad": (146.83, 220.00, 329.63),
                    "notes": [440.00, 369.99, 329.63, 369.99, 440.00, 587.33, 493.88, 440.00],
                },
            ]

            step_dur = 0.30
            n_step = int(self.SAMPLE_RATE * step_dur)
            t_step = np.linspace(0.0, step_dur, n_step, endpoint=False)

            note_env = np.exp(-4.8 * np.linspace(0.0, 1.0, n_step, endpoint=False)).astype(
                np.float32
            )
            att_n = min(n_step, 90)
            note_env[:att_n] *= np.linspace(0.0, 1.0, att_n, dtype=np.float32)

            half_n = n_step * 4
            t_half = np.linspace(0.0, step_dur * 4.0, half_n, endpoint=False)
            bass_env = np.exp(-3.0 * np.linspace(0.0, 1.0, half_n, endpoint=False)).astype(
                np.float32
            )

            all_bars = []
            for spec in bars_spec:
                bar_len = n_step * 8
                t_bar = np.linspace(0.0, step_dur * 8.0, bar_len, endpoint=False)
                swell = (
                    0.5
                    - 0.5
                    * np.cos(2.0 * np.pi * np.linspace(0.0, 1.0, bar_len, endpoint=False))
                ).astype(np.float32)
                swell = 0.65 + 0.35 * swell

                p1, p2, p3 = spec["pad"]
                pad_sig = (
                    0.45 * np.sin(2.0 * np.pi * p1 * t_bar)
                    + 0.30 * np.sin(2.0 * np.pi * p2 * t_bar)
                    + 0.25 * np.sin(2.0 * np.pi * p3 * t_bar)
                ).astype(np.float32) * 0.065 * swell

                b_low = self._wave_sample(spec["bass"][0], t_half, wave="bass") * bass_env * 0.14
                b_high = self._wave_sample(spec["bass"][1], t_half, wave="bass") * bass_env * 0.09
                bass_sig = np.concatenate([b_low, b_high]).astype(np.float32)

                mel_sig = np.zeros(bar_len, dtype=np.float32)
                for s_i, nf in enumerate(spec["notes"]):
                    st = s_i * n_step
                    mel_sig[st : st + n_step] += (
                        self._wave_sample(nf, t_step, wave="marimba") * note_env * 0.12
                    )

                all_bars.append(pad_sig + bass_sig + mel_sig)

            mix = np.concatenate(all_bars)
            fade_n = int(self.SAMPLE_RATE * 0.035)
            if len(mix) > fade_n * 2:
                mix[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
                mix[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)

            left = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
            delay_n = int(self.SAMPLE_RATE * 0.007)
            right_raw = np.concatenate([np.zeros(delay_n, dtype=np.float32), mix[:-delay_n]])
            right = np.clip(right_raw * 32767.0, -32768, 32767).astype(np.int16)
            stereo = np.column_stack((left, right))
            return pygame.sndarray.make_sound(stereo)
        except Exception:
            return None

    def _build_sounds(self) -> None:
        self._sounds["click"] = self._make_tone(
            [740, 987.77], [0.025, 0.032], wave="marimba", gain=0.16, decay_curve=1.2
        )
        self._sounds["hover"] = self._make_tone(
            [523.25], [0.020], wave="sine", gain=0.06, decay_curve=1.2
        )
        self._sounds["toggle"] = self._make_tone(
            [659.25, 987.77], [0.032, 0.048], wave="marimba", gain=0.15, decay_curve=1.2
        )
        self._sounds["correct"] = self._make_tone(
            [659.25, 783.99, 987.77, 1318.51],
            [0.050, 0.050, 0.060, 0.13],
            wave="marimba",
            gain=0.20,
            decay_curve=1.1,
        )
        self._sounds["wrong"] = self._make_tone(
            [246.94, 185.00],
            [0.080, 0.13],
            wave="triangle",
            gain=0.18,
            decay_curve=1.2,
        )
        self._sounds["complete"] = self._make_tone(
            [523.25, 659.25, 783.99, 1046.50],
            [0.07, 0.07, 0.08, 0.22],
            wave="marimba",
            gain=0.22,
            decay_curve=1.0,
        )
        self._sounds["ambient"] = self._make_ambient_loop()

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
                snd.set_volume(vol * 0.32 if music_on else 0.0)
            else:
                snd.set_volume(vol if sound_on else 0.0)

        ambient = self._sounds.get("ambient")
        if ambient is not None:
            if music_on and vol > 0.0:
                if self._ambient_channel is None or not self._ambient_channel.get_busy():
                    self._ambient_channel = ambient.play(loops=-1, fade_ms=450)
            else:
                if self._ambient_channel is not None:
                    self._ambient_channel.stop()
                    self._ambient_channel = None

    def play(self, name: str) -> None:
        if not self.enabled or not self.settings.get("sound", True):
            return
        if name == "ambient":
            self.sync_settings()
            return
        snd = self._sounds.get(name)
        if snd is not None:
            try:
                snd.set_volume(float(self.settings.get("volume", 0.75)))
                snd.play()
            except Exception:
                pass

