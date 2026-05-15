from pathlib import Path
from typing import Optional
import wave

import numpy as np
import sounddevice as sd

from luna.config.audio import MIC_CONFIG, WHISPER_CONFIG, INPUT_WAV


class SpeechInput:
    def __init__(self, input_wav_path: Optional[Path] = None, device_index: Optional[int] = None):
        self.channels = MIC_CONFIG["channels"]
        self.language = WHISPER_CONFIG["language"]
        self.device_index = device_index if device_index is not None else MIC_CONFIG.get("device_index", None)

        self._listening = False
        self._last_audio_path = Path(input_wav_path) if input_wav_path else Path(INPUT_WAV)
        self._whisper_model = None

        self.sample_rate = self._get_input_sample_rate()
        self._try_load_whisper()

    def _get_input_sample_rate(self) -> int:
        try:
            device_info = sd.query_devices(self.device_index, "input")
            default_rate = int(device_info["default_samplerate"])
            print(f"SpeechInput using mic sample rate: {default_rate}")
            return default_rate
        except Exception as e:
            fallback = 44100
            print(f"Could not query input device sample rate: {e}")
            print(f"Using fallback sample rate: {fallback}")
            return fallback

    def _try_load_whisper(self) -> None:
        try:
            from faster_whisper import WhisperModel

            self._whisper_model = WhisperModel(
                WHISPER_CONFIG["model_name"],
                device="cpu",
                compute_type=WHISPER_CONFIG.get("compute_type", "int8"),
            )
            print("Whisper model loaded successfully")
        except Exception as e:
            print(f"Whisper model load failed: {e}")
            self._whisper_model = None

    def is_ready(self) -> bool:
        return self._whisper_model is not None

    def start_listening(self) -> None:
        self._listening = True

    def stop_listening(self) -> None:
        self._listening = False

    def record_to_wav(self, output_path: Optional[Path] = None, duration: Optional[int] = None) -> Path:
        path = Path(output_path) if output_path else self._last_audio_path
        seconds = duration if duration is not None else MIC_CONFIG["record_seconds"]

        print(f"Recording to WAV: {path} for {seconds}s")

        audio = self._record_chunk(
            seconds=seconds,
            sample_rate=self.sample_rate,
            channels=self.channels,
        )
        self._save_wav(path, audio, self.sample_rate)
        self._last_audio_path = path
        return path

    def transcribe_file(self, wav_path: Path) -> Optional[str]:
        if self._whisper_model is None:
            print("Whisper not ready")
            return None

        try:
            print(f"Transcribing file: {wav_path}")
            segments, _ = self._whisper_model.transcribe(
                str(wav_path),
                language=self.language,
                beam_size=WHISPER_CONFIG.get("beam_size", 1),
                vad_filter=WHISPER_CONFIG.get("vad_filter", True),
            )
            text = " ".join(segment.text.strip() for segment in segments).strip()
            print("Transcribed text:", text)
            return text or None
        except Exception as e:
            print(f"Transcription failed: {e}")
            return None

    def listen_and_transcribe(self, wav_path: Optional[Path] = None, duration: Optional[int] = None) -> Optional[str]:
        saved_path = self.record_to_wav(output_path=wav_path, duration=duration)
        return self.transcribe_file(saved_path)

    def transcribe_once(self) -> Optional[str]:
        if not self._listening:
            return None

        audio = self._record_chunk(
            seconds=4,
            sample_rate=self.sample_rate,
            channels=self.channels,
        )
        self._save_wav(self._last_audio_path, audio, self.sample_rate)

        return self.transcribe_file(self._last_audio_path)

    def _record_chunk(self, seconds: int, sample_rate: int, channels: int) -> np.ndarray:
        try:
            frames = int(seconds * sample_rate)
            print(
                f"Recording audio: seconds={seconds}, "
                f"sample_rate={sample_rate}, channels={channels}, device={self.device_index}"
            )
            recording = sd.rec(
                frames,
                samplerate=sample_rate,
                channels=channels,
                dtype="int16",
                device=self.device_index,
            )
            sd.wait()
            print("Recording complete")
            return recording
        except Exception as e:
            print(f"Audio recording failed: {e}")
            return np.zeros((int(seconds * sample_rate), channels), dtype=np.int16)

    def _save_wav(self, path: Path, audio: np.ndarray, sample_rate: int) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)

        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(audio.shape[1] if len(audio.shape) > 1 else 1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(audio.tobytes())

        print(f"WAV saved: {path}")