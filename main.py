#!/usr/bin/python3
import time
import cv2

from luna.perception.ww import WakeWordDetector
from luna.perception.camera import Camera
from luna.perception.face_detection import FaceDetector
from luna.actions.servo_controller import ServoController
from luna.actions.gestures import GestureController
from luna.actions.speaker import Speaker
from luna.actions.lcd import LCDDisplay
from luna.perception.facememory import FaceMemory
from luna.perception.speech_input import SpeechInput
from luna.utils.name_parser import extract_name
from luna.config.audio import INPUT_WAV
from luna.brain.conversation import ConversationManager
from luna.config.llm import LLM_CONFIG

ACCESS_KEY = "6zdCft4IASCT14o39yZjFLrkuO6RdWLF9/FqXHLpl0tuYt5OBhYTuQ=="

KEYWORD_PATH = "/home/luna/luna/wakewords/hey-luna_en_raspberry-pi_v4_0_0.ppn"

WAKE_TRACK_SECONDS = 2.5
SEARCH_HOLD_SECONDS = 0.6


def create_wake_detector():
    return WakeWordDetector(
        access_key=ACCESS_KEY,
        keyword_path=KEYWORD_PATH,
        input_device_index=None,
    )


def wake_head_motion(servo: ServoController):
    start = servo.get_angle("head_yaw")
    servo.move_smooth("head_yaw", start + 8)
    servo.move_smooth("head_yaw", start)


def get_largest_face(frame, detector):
    faces = detector.detect(frame)
    if not faces:
        return None
    faces.sort(key=lambda f: f[2] * f[3], reverse=True)
    return faces[0]


def get_rotated_frame(camera):
    frame = camera.get_frame()
    if frame is None:
        return None
    return cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)


def try_find_face(camera, detector, tries=25, delay=0.08):
    for _ in range(tries):
        frame = get_rotated_frame(camera)
        if frame is None:
            time.sleep(delay)
            continue

        face = get_largest_face(frame, detector)
        if face is not None:
            x, y, w, h = face
            return {
                "frame": frame,
                "face": face,
                "center_x": x + w // 2,
                "center_y": y + h // 2,
            }

        time.sleep(delay)

    return None


def normalize_face_crop(face_crop):
    if face_crop is None or face_crop.size == 0:
        return None

    if len(face_crop.shape) == 3 and face_crop.shape[2] == 4:
        return cv2.cvtColor(face_crop, cv2.COLOR_BGRA2BGR)

    if len(face_crop.shape) == 3 and face_crop.shape[2] == 3:
        return face_crop

    return None


def track_face_for_seconds(camera, detector, servo, lcd, seconds=2.5):
    end_time = time.time() + seconds
    lost_count = 0

    while time.time() < end_time:
        frame = get_rotated_frame(camera)
        if frame is None:
            time.sleep(0.07)
            continue

        face = get_largest_face(frame, detector)
        if face is not None:
            lost_count = 0
            x, y, w, h = face
            center_x = x + w // 2
            center_y = y + h // 2

            print(f"Tracking face at x={center_x}, y={center_y}, w={w}, h={h}")
            servo.track_face_x_head_only(center_x, frame_width=frame.shape[1])
            lcd.show_face(x=center_x, y=center_y, emotion="happy")
        else:
            lost_count += 1
            print(f"Face lost during tracking ({lost_count})")
            lcd.show_face(x=160, y=120, emotion="neutral")

            if lost_count >= 6:
                print("Stopping tracking after repeated face loss")
                break

        time.sleep(0.07)


def handle_face_identity(result, memory, speech_input, speaker, lcd, wake):
    x, y, w, h = result["face"]
    face_crop = result["frame"][y:y+h, x:x+w]
    face_crop = normalize_face_crop(face_crop)

    if face_crop is None:
        lcd.show_face(x=160, y=120, emotion="sad")
        lcd.show_text("Face crop failed", emotion="sad")
        speaker.speak("I could not process the face clearly.")
        return wake

    name = memory.identify_face_crop(face_crop)

    if name:
        greet_text = f"Hello {name}"
        lcd.show_face(
            x=result["center_x"],
            y=result["center_y"],
            emotion="happy",
        )
        lcd.show_text(greet_text, emotion="happy")
        speaker.speak(greet_text)
        return wake

    lcd.show_face(
        x=result["center_x"],
        y=result["center_y"],
        emotion="surprise",
    )
    lcd.show_text("What is your name?", emotion="surprise")
    speaker.speak("I don't know you yet. What is your name?")

    wake.cleanup()
    time.sleep(0.5)

    spoken_text = speech_input.listen_and_transcribe(INPUT_WAV, duration=4)
    print("Transcribed name text:", spoken_text)

    new_name = extract_name(spoken_text) if spoken_text else None

    if new_name:
        saved = memory.add_face_crop(face_crop, new_name)

        if saved:
            reply = f"Nice to meet you, {new_name}"
            lcd.show_face(
                x=result["center_x"],
                y=result["center_y"],
                emotion="happy",
            )
            lcd.show_text(reply, emotion="happy")
            speaker.speak(reply)
        else:
            lcd.show_face(x=160, y=120, emotion="sad")
            lcd.show_text("Face save failed", emotion="sad")
            speaker.speak("I heard your name, but I could not save your face.")
    else:
        lcd.show_face(x=160, y=120, emotion="sad")
        lcd.show_text("Name not clear", emotion="sad")
        speaker.speak("Sorry, I could not understand your name.")

    return create_wake_detector()


def look_around_for_face(camera, detector, servo, speaker, lcd, memory, speech_input, wake):
    start_head = 70

    search_positions = [
        start_head - 20,
        start_head - 10,
        start_head,
        start_head + 10,
        start_head + 20,
        start_head,
    ]

    for target in search_positions:
        servo.move_smooth("head_yaw", target)
        lcd.show_face(x=160, y=120, emotion="neutral")
        lcd.show_text("Searching...", emotion="neutral")
        time.sleep(SEARCH_HOLD_SECONDS)

        result = try_find_face(camera, detector, tries=15, delay=0.08)
        if result is not None:
            print(
                f"Face found while searching at "
                f"x={result['center_x']}, y={result['center_y']}, "
                f"w={result['face'][2]}, h={result['face'][3]}"
            )

            wake = handle_face_identity(result, memory, speech_input, speaker, lcd, wake)
            track_face_for_seconds(camera, detector, servo, lcd, seconds=WAKE_TRACK_SECONDS)
            return True, wake

    return False, wake
def conversation_session(camera, detector, servo, lcd, speaker, speech_input, convo, known_name=None):
    convo.reset()

    lcd.show_face(x=160, y=120, emotion="happy")
    lcd.show_text("How can I help?", emotion="happy")
    speaker.speak("How can I help?")

    turns = 0

    while turns < LLM_CONFIG["max_turns"]:
        user_text = speech_input.listen_and_transcribe(INPUT_WAV, duration=5)
        print("User said:", user_text)

        if not user_text:
            lcd.show_face(x=160, y=120, emotion="sad")
            lcd.show_text("I didn't catch that", emotion="sad")
            speaker.speak("I didn't catch that.")
            turns += 1
            continue

        cleaned = user_text.lower().strip()
        if cleaned in {"bye", "goodbye", "stop", "exit"}:
            lcd.show_face(x=160, y=120, emotion="neutral")
            lcd.show_text("Goodbye", emotion="neutral")
            speaker.speak("Goodbye.")
            break

        turn = convo.handle_turn(
            user_text=user_text,
            emotion="neutral",
            known_name=known_name,
        )

        print("Luna reply:", turn.assistant_text)

        lcd.show_face(x=160, y=120, emotion="happy")
        lcd.show_text(turn.assistant_text[:40], emotion="happy")
        speaker.speak(turn.assistant_text)

        try:
            track_face_for_seconds(camera, detector, servo, lcd, seconds=1.2, emotion="happy")
        except Exception as e:
            print(f"Tracking during conversation failed: {e}")

        turns += 1


def main():
    wake = create_wake_detector()

    camera = Camera()
    detector = FaceDetector(min_detection_confidence=0.35, model_selection=0)
    memory = FaceMemory()
    speech_input = SpeechInput(device_index=1)
    servo = ServoController()
    gestures = GestureController(servo)
    speaker = Speaker()
    convo = ConversationManager()

    servo.initialize()
    speaker.initialize()
    camera.open()

    lcd = LCDDisplay()
    lcd.initialize()
    lcd.show_face(x=160, y=120, emotion="neutral")
    lcd.show_text("Listening...", emotion="neutral")

    print("Listening for wake word: Luna")
    print("Speaker backend:", speaker.backend())

    try:
        while True:
            if wake.listen_for_wake_word():
                print("Wake word detected: Luna")

                lcd.show_face(x=160, y=120, emotion="happy")
                lcd.show_text("Yes?", emotion="happy")

                wake_head_motion(servo)
                gestures.greeting()

                known_name = None
                result = try_find_face(camera, detector, tries=15, delay=0.05)

                if result is not None:
                    print(
                        f"Face found after wake at "
                        f"x={result['center_x']}, y={result['center_y']}, "
                        f"w={result['face'][2]}, h={result['face'][3]}"
                    )

                    wake, known_name = handle_face_identity(
                        result, memory, speech_input, speaker, lcd, wake
                    )
                    track_face_for_seconds(
                        camera, detector, servo, lcd, seconds=WAKE_TRACK_SECONDS
                    )

                    conversation_session(
                        camera=camera,
                        detector=detector,
                        servo=servo,
                        lcd=lcd,
                        speaker=speaker,
                        speech_input=speech_input,
                        convo=convo,
                        known_name=known_name,
                    )

                else:
                    print("No face found after wake")
                    lcd.show_face(x=160, y=120, emotion="happy")
                    lcd.show_text("I can't see you clearly", emotion="happy")
                    speaker.speak("I heard you, but I cannot see you clearly")
                    time.sleep(0.2)

                    found_while_searching, wake, known_name = look_around_for_face(
                        camera, detector, servo, speaker, lcd, memory, speech_input, wake
                    )

                    if found_while_searching:
                        conversation_session(
                            camera=camera,
                            detector=detector,
                            servo=servo,
                            lcd=lcd,
                            speaker=speaker,
                            speech_input=speech_input,
                            convo=convo,
                            known_name=known_name,
                        )
                    else:
                        print("Still no face found after looking around")
                        lcd.show_face(x=160, y=120, emotion="sad")
                        lcd.show_text("No face found", emotion="sad")

                servo.neutral_pose(smooth=True)
                lcd.show_face(x=160, y=120, emotion="neutral")
                lcd.show_text("Listening...", emotion="neutral")
                print("Returning to idle, listening for wake word...")
                time.sleep(0.8)

    except KeyboardInterrupt:
        print("\nStopped")

    finally:
        wake.cleanup()
        camera.close()
        detector.close()
        lcd.shutdown()


if __name__ == "__main__":
    main()