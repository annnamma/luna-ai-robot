"""
face_detection.py

MediaPipe-based face detection for Luna.

Keeps the structured Face output used by the robot state layer,
while replacing Haar cascade with MediaPipe face detection.
"""

from typing import List
import cv2
import mediapipe as mp

from luna.state.robot_state import Face


class FaceDetector:
    def __init__(self, min_detection_confidence: float = 0.35, model_selection: int = 0):
        self.min_detection_confidence = min_detection_confidence
        self.model_selection = model_selection

        self._mp_face = mp.solutions.face_detection
        self._detector = self._mp_face.FaceDetection(
            model_selection=self.model_selection,
            min_detection_confidence=self.min_detection_confidence,
        )

    def _prepare_rgb(self, image):
        """
        Convert incoming camera frame to RGB for MediaPipe.

        Picamera2 preview often gives 4-channel XBGR/BGRA-style frames.
        OpenCV usually interprets these as BGRA in memory, so BGRA2RGB works.
        """
        if image is None:
            return None

        if len(image.shape) == 3 and image.shape[2] == 4:
            rgb = cv2.cvtColor(image, cv2.COLOR_BGRA2RGB)
        elif len(image.shape) == 3 and image.shape[2] == 3:
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            return None

        # Make sure array layout is safe for MediaPipe
        rgb = rgb.copy()
        return rgb

    def detect_faces(self, frame) -> List[Face]:
        if frame is None or frame.image is None:
            return []

        image = frame.image
        height, width = image.shape[:2]

        rgb = self._prepare_rgb(image)
        if rgb is None:
            return []

        results = self._detector.process(rgb)

        faces: List[Face] = []

        if not results.detections:
            return faces

        for idx, detection in enumerate(results.detections):
            bbox = detection.location_data.relative_bounding_box

            x = int(bbox.xmin * width)
            y = int(bbox.ymin * height)
            w = int(bbox.width * width)
            h = int(bbox.height * height)

            # Clamp safely to frame bounds
            x = max(0, x)
            y = max(0, y)
            w = max(0, min(w, width - x))
            h = max(0, min(h, height - y))

            if w <= 0 or h <= 0:
                continue

            score = 0.0
            if detection.score:
                score = float(detection.score[0])

            faces.append(
                Face(
                    face_id=idx,
                    center_x=int(x + w / 2),
                    center_y=int(y + h / 2),
                    width=int(w),
                    height=int(h),
                    confidence=score,
                )
            )

        # Largest face first
        faces.sort(key=lambda f: f.width * f.height, reverse=True)
        return faces

    def detect(self, image) -> List[tuple]:
        """
        Convenience method for older code paths that expect raw bounding boxes.
        Returns: [(x, y, w, h), ...]
        """
        if image is None:
            return []

        class _TempFrame:
            def __init__(self, img):
                self.image = img

        faces = self.detect_faces(_TempFrame(image))
        boxes = []

        for face in faces:
            x = int(face.center_x - face.width / 2)
            y = int(face.center_y - face.height / 2)
            boxes.append((x, y, face.width, face.height))

        return boxes

    def close(self) -> None:
        try:
            self._detector.close()
        except Exception:
            pass