import audioop
import struct
import pyaudio
import pvporcupine


class WakeWordDetector:
    def __init__(self, access_key, keyword_path, input_device_index=None):
        self.access_key = access_key
        self.keyword_path = keyword_path
        self.input_device_index = input_device_index

        self.porcupine = pvporcupine.create(
            access_key=self.access_key,
            keyword_paths=[self.keyword_path]
        )

        self.pa = pyaudio.PyAudio()

        self.target_rate = self.porcupine.sample_rate
        self.frame_length = self.porcupine.frame_length
        self.input_rate = 44100

        self.input_frame_length = int(self.frame_length * self.input_rate / self.target_rate)

        if self.input_device_index is None:
            self.input_device_index = self._find_input_device()

        print(f"Using mic index: {self.input_device_index}")
        print(f"Mic input rate: {self.input_rate}")
        print(f"Porcupine target rate: {self.target_rate}")
        print(f"Input frame length: {self.input_frame_length}")
        print(f"Porcupine frame length: {self.frame_length}")

        self.stream = self.pa.open(
            rate=self.input_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            input_device_index=self.input_device_index,
            frames_per_buffer=self.input_frame_length,
        )

        self._state = None

    def _find_input_device(self):
        for i in range(self.pa.get_device_count()):
            info = self.pa.get_device_info_by_index(i)
            if info["maxInputChannels"] > 0:
                print(f"Auto-selected input device {i}: {info['name']}")
                return i
        raise RuntimeError("No valid input microphone found")

    def listen_for_wake_word(self):
        raw_pcm = self.stream.read(self.input_frame_length, exception_on_overflow=False)

        converted, self._state = audioop.ratecv(
            raw_pcm,
            2,
            1,
            self.input_rate,
            self.target_rate,
            self._state
        )

        needed_bytes = self.frame_length * 2
        if len(converted) < needed_bytes:
            return False

        converted = converted[:needed_bytes]
        pcm = struct.unpack_from("h" * self.frame_length, converted)

        result = self.porcupine.process(pcm)
        return result >= 0

    def cleanup(self):
        if hasattr(self, "stream") and self.stream is not None:
            self.stream.stop_stream()
            self.stream.close()

        if hasattr(self, "pa") and self.pa is not None:
            self.pa.terminate()

        if hasattr(self, "porcupine") and self.porcupine is not None:
            self.porcupine.delete()