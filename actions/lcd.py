#!/usr/bin/python3
"""
lcd_display.py

Final LCD face module for Luna.
- Waveshare 2-inch LCD
- blinking eyes
- pupil movement
- simple emotion expressions
- reusable class structure
"""

import os
import sys
import time
from typing import Optional

from PIL import Image, ImageDraw, ImageFont


class LCDDisplay:
    def __init__(self):
        self.initialized = False
        self.enabled = False
        self.disp = None

        self.width = 320
        self.height = 240
        self.rotation = 180

        self.last_blink = time.time()
        self.blink_interval = 3.0
        self.blink_duration = 0.15

        # Face layout
        self.eye_radius = 30
        self.pupil_radius = 8
        self.left_eye = (75, 80)
        self.right_eye = (245, 80)

    def initialize(self):
        try:
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
            waveshare_path = os.path.join(
                project_root,
                "LCD_Module_RPI_code",
                "RaspberryPi",
                "python"
            )

            if waveshare_path not in sys.path:
                sys.path.append(waveshare_path)

            from lib.LCD_2inch import LCD_2inch

            self.disp = LCD_2inch()
            self.disp.Init()
            self.disp.clear()
            self.disp.bl_DutyCycle(100)

            self.enabled = True
            self.initialized = True
            print("[LCD] initialized successfully")

        except Exception as e:
            self.enabled = False
            self.initialized = True
            print(f"[LCD] init failed: {e}")

    def clamp(self, val, low, high):
        return max(low, min(high, val))

    def _draw_face(
        self,
        x: int = 160,
        y: int = 120,
        open_eye: bool = True,
        emotion: str = "neutral"
    ):
        img = Image.new("RGB", (self.width, self.height), "BLACK")
        draw = ImageDraw.Draw(img)

        # Convert face position to pupil offset
        nx = (x - 160) / 160.0
        ny = (y - 120) / 120.0

        pupil_dx = int(self.clamp(nx * 12, -12, 12))
        pupil_dy = int(self.clamp(ny * 10, -10, 10))

        # Eyebrows
        if emotion == "angry":
            draw.line((35, 40, 95, 55), fill="WHITE", width=4)
            draw.line((225, 55, 285, 40), fill="WHITE", width=4)

        elif emotion == "sad":
            draw.line((35, 55, 95, 40), fill="WHITE", width=4)
            draw.line((225, 40, 285, 55), fill="WHITE", width=4)

        elif emotion == "happy":
            draw.arc((35, 25, 95, 55), 0, 180, fill="WHITE", width=3)
            draw.arc((225, 25, 285, 55), 0, 180, fill="WHITE", width=3)

        # Eyes
        if open_eye:
            for ex, ey in [self.left_eye, self.right_eye]:
                draw.ellipse(
                    (ex - self.eye_radius, ey - self.eye_radius,
                     ex + self.eye_radius, ey + self.eye_radius),
                    fill="WHITE"
                )

                draw.ellipse(
                    (
                        ex - self.pupil_radius + pupil_dx,
                        ey - self.pupil_radius + pupil_dy,
                        ex + self.pupil_radius + pupil_dx,
                        ey + self.pupil_radius + pupil_dy
                    ),
                    fill="BLACK"
                )
        else:
            draw.line((45, 80, 105, 80), fill="WHITE", width=4)
            draw.line((215, 80, 275, 80), fill="WHITE", width=4)

        # Mouth
        if emotion == "happy":
            draw.arc((110, 140, 210, 210), 0, 180, fill="WHITE", width=4)

        elif emotion == "sad":
            draw.arc((110, 160, 210, 220), 180, 360, fill="WHITE", width=4)

        elif emotion in ("surprise", "surprised"):
            draw.ellipse((145, 155, 175, 190), outline="WHITE", width=4)

        elif emotion == "angry":
            draw.line((120, 185, 200, 175), fill="WHITE", width=4)
        elif emotion == "speaking":
            draw.arc((125, 168, 195, 200), 180, 360, fill="WHITE", width=4)

        else:
            draw.line((120, 175, 200, 175), fill="WHITE", width=4)

        return img

    def _show_image(self, img):
        if self.enabled and self.disp is not None:
            self.disp.ShowImage(img.rotate(self.rotation))

    def show_face(self, x: int = 160, y: int = 120, emotion: str = "neutral"):
        if not self.enabled:
            return

        now = time.time()

        if now - self.last_blink > self.blink_interval:
            blink_img = self._draw_face(x=x, y=y, open_eye=False, emotion=emotion)
            self._show_image(blink_img)
            time.sleep(self.blink_duration)
            self.last_blink = now

        img = self._draw_face(x=x, y=y, open_eye=True, emotion=emotion)
        self._show_image(img)

    def show_text(self, text: str, emotion: str = "neutral"):
        if not self.enabled:
            return

        img = self._draw_face(160, 120, True, emotion)
        draw = ImageDraw.Draw(img)

        try:
            font = ImageFont.load_default()
        except Exception:
            font = None

        draw.rectangle((0, 200, self.width, self.height), fill="BLACK")
        draw.text((10, 210), text[:40], fill="WHITE", font=font)

        self._show_image(img)

    def clear(self):
        if self.enabled and self.disp is not None:
            try:
                self.disp.clear()
            except Exception:
                pass

    def shutdown(self):
        if self.enabled and self.disp is not None:
            try:
                self.disp.clear()
            except Exception:
                pass

            try:
                self.disp.module_exit()
            except Exception:
                pass