# Luna Software-Only Skeleton

This is a simulation-friendly, hardware-independent version of Luna.

## Run

From the folder above `luna/`:

```bash
python -m luna.main
```

## Run tests

```bash
python -m unittest discover -s luna/tests
```

## Notes

The following modules are mocks/stubs for laptop development:
- perception/camera.py
- perception/face_detection.py
- perception/emotion_detector.py
- perception/speech_input.py
- actions/lcd_display.py
- actions/servo_controller.py
- actions/speaker.py

You can later replace their internals with real Raspberry Pi hardware code while keeping the same public methods.
