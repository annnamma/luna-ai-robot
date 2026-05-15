"""
camera.py

Pi-ready camera adapter for Luna.

Priority:
1. Picamera2
2. OpenCV VideoCapture fallback
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
import time

from luna.config.hardware import CAMERA_CONFIG

try:
    from luna.utils.logger import logger
except Exception:
    logger = None


@dataclass
class CameraFrame:
    frame_id: int
    width: int
    height: int
    image: Any
    metadata: Dict[str, Any]


class Camera:
    def __init__(self, width: int = None, height: int = None, fps: int = None):
        self.width = width or CAMERA_CONFIG.get("default_width", 1280)
        self.height = height or CAMERA_CONFIG.get("default_height", 720)
        self.fps = fps or CAMERA_CONFIG.get("default_fps", 20)

        self._opened = False
        self._frame_index = 0
        self._backend = None
        self._picam2 = None
        self._cap = None

    def open(self) -> None:
        if self._opened:
            return

        if CAMERA_CONFIG.get("use_picamera2", True):
            try:
                from picamera2 import Picamera2

                self._picam2 = Picamera2()
                config = self._picam2.create_preview_configuration(
                    main={"size": (self.width, self.height)}
                )
                self._picam2.configure(config)
                self._picam2.start()

                # small warm-up delay
                time.sleep(1.0)

                self._backend = "picamera2"
                self._opened = True

                if logger:
                    logger.info(f"Camera opened with Picamera2 at {self.width}x{self.height}")
                return

            except Exception as exc:
                self._picam2 = None
                if logger:
                    logger.warning(f"Picamera2 open failed, falling back to OpenCV: {exc}")

        try:
            import cv2

            self._cap = cv2.VideoCapture(CAMERA_CONFIG.get("camera_index_fallback", 0))
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self._cap.set(cv2.CAP_PROP_FPS, self.fps)

            if not self._cap.isOpened():
                raise RuntimeError("OpenCV camera open failed")

            self._backend = "opencv"
            self._opened = True

            if logger:
                logger.info(f"Camera opened with OpenCV at {self.width}x{self.height}")

        except Exception as exc:
            if logger:
                logger.error(f"Could not open camera using Picamera2 or OpenCV: {exc}")
            raise RuntimeError(f"Could not open camera using Picamera2 or OpenCV: {exc}") from exc

    def close(self) -> None:
        if self._backend == "picamera2" and self._picam2 is not None:
            try:
                self._picam2.stop()
            except Exception:
                pass
            self._picam2 = None

        if self._backend == "opencv" and self._cap is not None:
            try:
                self._cap.release()
            except Exception:
                pass
            self._cap = None

        self._opened = False
        self._backend = None

        if logger:
            logger.info("Camera closed")

    def is_open(self) -> bool:
        return self._opened

    def read(self) -> Optional[CameraFrame]:
        if not self._opened:
            return None

        image = None

        try:
            if self._backend == "picamera2":
                image = self._picam2.capture_array()

            elif self._backend == "opencv":
                ok, frame = self._cap.read()
                if not ok:
                    return None
                image = frame

            if image is None:
                return None

            frame = CameraFrame(
                frame_id=self._frame_index,
                width=self.width,
                height=self.height,
                image=image,
                metadata={
                    "backend": self._backend,
                    "timestamp": time.time(),
                },
            )
            self._frame_index += 1
            return frame

        except Exception as exc:
            if logger:
                logger.error(f"Camera read failed: {exc}")
            return None

    def get_frame(self) -> Optional[Any]:
        """
        Convenience method:
        Returns only the raw image array instead of CameraFrame.
        """
        frame = self.read()
        return frame.image if frame else None