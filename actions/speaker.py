from typing import List
import subprocess
from pathlib import Path
from shutil import which

from luna.config.audio import PIPER_CONFIG


class Speaker:
    def __init__(self):
        self.spoken_log: List[str] = []
        self.initialized = False
        self._backend = "log"

        self.piper_binary = str(PIPER_CONFIG["binary_path"])
        self.model_path = Path(PIPER_CONFIG["model_path"])
        self.output_wav = Path(PIPER_CONFIG["output_wav_path"])
        self.player = PIPER_CONFIG.get("audio_player", "plughw:0,0")

    def initialize(self) -> None:
        piper_available = Path(self.piper_binary).exists() or which(self.piper_binary) is not None
        aplay_available = which("aplay") is not None
        model_available = self.model_path.exists()

        if piper_available and aplay_available and model_available:
            self._backend = "piper"
        else:
            self._backend = "log"

        self.initialized = True
        print(f"[Speaker] initialized with backend: {self._backend}")
        print(f"[Speaker] player device: {self.player}")
        print(f"[Speaker] piper path: {self.piper_binary}")
        print(f"[Speaker] model path: {self.model_path}")

    def speak(self, text: str) -> None:
        if not text:
            return

        if not self.initialized:
            self.initialize()

        self.spoken_log.append(text)
        print(f"[Speaker] speak requested: {text}")

        if self._backend == "piper":
            try:
                self.synthesize(text)
                self.play()
            except Exception as e:
                print(f"[Speaker] Piper failed: {e}")
                print(f"[Speaker] LOG ONLY: {text}")
        else:
            print(f"[Speaker] LOG ONLY: {text}")

    def synthesize(self, text: str) -> None:
        self.output_wav.parent.mkdir(parents=True, exist_ok=True)

        if self.output_wav.exists():
            try:
                self.output_wav.unlink()
            except Exception:
                pass

        cmd = [
            self.piper_binary,
            "--model",
            str(self.model_path),
            "--output_file",
            str(self.output_wav),
        ]

        print("[Speaker] synthesizing with Piper...")
        process = subprocess.run(
            cmd,
            input=text.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        stdout_text = process.stdout.decode("utf-8", errors="ignore").strip()
        stderr_text = process.stderr.decode("utf-8", errors="ignore").strip()

        if stdout_text:
            print(f"[Speaker] Piper stdout: {stdout_text}")
        if stderr_text:
            print(f"[Speaker] Piper stderr: {stderr_text}")

        if process.returncode != 0:
            raise RuntimeError(stderr_text or "Piper synthesis failed")

        if not self.output_wav.exists():
            raise RuntimeError("Piper did not create output WAV")

        if self.output_wav.stat().st_size == 0:
            raise RuntimeError("Piper created empty WAV file")

    def play(self) -> None:
        cmd = ["aplay", "-D", self.player, str(self.output_wav)]
        print(f"[Speaker] playing: {' '.join(cmd)}")

        process = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        stdout_text = process.stdout.decode("utf-8", errors="ignore").strip()
        stderr_text = process.stderr.decode("utf-8", errors="ignore").strip()

        if stdout_text:
            print(f"[Speaker] aplay stdout: {stdout_text}")
        if stderr_text:
            print(f"[Speaker] aplay stderr: {stderr_text}")

        if process.returncode != 0:
            raise RuntimeError(stderr_text or "aplay failed")

    def last_utterance(self) -> str:
        return self.spoken_log[-1] if self.spoken_log else ""

    def backend(self) -> str:
        return self._backend

    def test(self) -> None:
        self.speak("Hello, I am Luna")