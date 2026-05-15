"""
main.py

Simulation-friendly Luna main loop with continuous tracking.

Flow:
- wake
- search face
- lock on face
- track continuously
- sample emotion every few loops
- start conversation
- listen / think / speak while still tracking
- goodbye
"""

import time

from config.hardware import TRACKING_CONFIG, CAMERA_CONFIG
from config.audio import ROUTING_CONFIG
from state.robot_state import RobotState
from perception.camera import Camera
from perception.face_detection import FaceDetector
from perception.face_tracking import FaceTracker
from perception.emotion_detector import EmotionDetector
from perception.speech_input import SpeechInput
from brain.emotion_state import EmotionState
from brain.conversation_manager import ConversationManager
from brain.state_machine import StateMachine, RobotMode
from actions.lcd_display import LCDDisplay
from actions.servo_controller import ServoController
from actions.speaker import Speaker
from behaviors.track_face_behavior import TrackFaceBehavior


def build_demo_script():
    frames = [
        {"faces": [], "emotion": {"label": "neutral", "confidence": 0.4}},
        {"faces": [{"face_id": 1, "center_x": 470, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.90}},
        {"faces": [{"face_id": 1, "center_x": 450, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.88}},
        {"faces": [{"face_id": 1, "center_x": 420, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.91}},
        {"faces": [{"face_id": 1, "center_x": 390, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.89}},
        {"faces": [{"face_id": 1, "center_x": 360, "center_y": 240}], "emotion": {"label": "neutral", "confidence": 0.70}},
        {"faces": [{"face_id": 1, "center_x": 340, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.93}},
        {"faces": [{"face_id": 1, "center_x": 320, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.92}},
        {"faces": [{"face_id": 1, "center_x": 300, "center_y": 240}], "emotion": {"label": "neutral", "confidence": 0.76}},
        {"faces": [{"face_id": 1, "center_x": 280, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.91}},
        {"faces": [{"face_id": 1, "center_x": 260, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.94}},
        {"faces": [{"face_id": 1, "center_x": 240, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.95}},
        {"faces": [{"face_id": 1, "center_x": 260, "center_y": 240}], "emotion": {"label": "neutral", "confidence": 0.65}},
        {"faces": [{"face_id": 1, "center_x": 290, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.88}},
        {"faces": [{"face_id": 1, "center_x": 320, "center_y": 240}], "emotion": {"label": "happy", "confidence": 0.90}},
    ]

    utterances = [
        "hello luna",
        "what is your name",
        "how are you",
        "goodbye",
    ]
    return frames, utterances


def main():
    robot_state = RobotState()

    camera = Camera(
        width=CAMERA_CONFIG["default_width"],
        height=CAMERA_CONFIG["default_height"],
        fps=CAMERA_CONFIG["default_fps"],
    )
    face_detector = FaceDetector()
    face_tracker = FaceTracker(
        frame_width=TRACKING_CONFIG["frame_width"],
        frame_height=TRACKING_CONFIG["frame_height"],
        deadband_px=TRACKING_CONFIG["deadband_px"],
        head_gain=TRACKING_CONFIG["head_gain"],
        base_gain=0.03,
        max_step_deg=TRACKING_CONFIG["max_step_deg"],
        smoothing=0.6,
        base_follow_threshold_px=80,
    )
    emotion_detector = EmotionDetector(
        model_path="models/facial_expression_recognition_mobilefacenet_2022july_int8.onnx"
    )
    speech_input = SpeechInput()
    emotion_state = EmotionState(sample_window_size=4, min_confidence=0.6)
    conversation_manager = ConversationManager(
        simple_query_max_words=ROUTING_CONFIG["simple_query_max_words"]
    )
    state_machine = StateMachine()
    lcd = LCDDisplay()
    servos = ServoController()
    speaker = Speaker()
    track_behavior = TrackFaceBehavior(face_detector, face_tracker, servos, lcd)

    frames, utterances = build_demo_script()
    camera.load_script(frames)
    speech_input.load_script(utterances)

    lcd.initialize()
    servos.initialize()
    speaker.initialize()
    camera.open()

    print("=== Luna Continuous Tracking Simulation Start ===")

    state_machine.transition("wake")
    robot_state.mode = state_machine.state.value
    robot_state.is_awake = True
    lcd.show_face("wake")
    print(f"STATE -> {robot_state.mode}")

    state_machine.transition("ready")
    robot_state.mode = state_machine.state.value
    print(f"STATE -> {robot_state.mode}")

    stable_lock_count = 0
    engaged = False
    loop_counter = 0
    last_emotion_refresh_loop = -999

    speech_input_started = False

    while True:
        loop_counter += 1
        frame = camera.read()

        if frame is None:
            break

        # Continuous tracking on every loop
        tracking_result = track_behavior.step(frame, current_emotion=robot_state.current_emotion)
        target = tracking_result["target"]

        if target is not None:
            robot_state.target.face = target
            robot_state.head_yaw = tracking_result["head_yaw"]
            robot_state.base_yaw = tracking_result["base_yaw"]

            print(
                f"Tracking | x={target.center_x} "
                f"| head={robot_state.head_yaw:.2f} "
                f"| base={robot_state.base_yaw:.2f} "
                f"| d_head={tracking_result.get('head_yaw_delta', 0.0):.2f} "
                f"| d_base={tracking_result.get('base_yaw_delta', 0.0):.2f}"
            )

            if state_machine.state == RobotMode.SEARCH_FACE:
                state_machine.transition("face_found")
                robot_state.mode = state_machine.state.value

            stable_lock_count += 1
        else:
            stable_lock_count = 0
            if engaged:
                print("Face lost. Returning to search.")
            engaged = False
            robot_state.current_emotion = "neutral"
            state_machine.set_state(RobotMode.SEARCH_FACE)
            robot_state.mode = state_machine.state.value
            continue

        if state_machine.state == RobotMode.TRACK_FACE and stable_lock_count >= 3:
            state_machine.transition("stable_lock")
            robot_state.mode = state_machine.state.value

        # Emotion refresh only sometimes, not every frame
        if target is not None and (loop_counter - last_emotion_refresh_loop >= 3):
            snapshot = emotion_detector.detect_emotion(frame, timestamp=time.time())
            emotion_state.add_sample(snapshot)
            stable = emotion_state.refresh_if_ready()
            if stable is not None:
                robot_state.current_emotion = stable
                last_emotion_refresh_loop = loop_counter
                print(f"Emotion refreshed -> {stable}")

        if state_machine.state == RobotMode.SAMPLE_EMOTION:
            state_machine.transition("emotion_ready")
            robot_state.mode = state_machine.state.value

        if state_machine.state == RobotMode.START_CONVERSATION:
            greeting = f"Hello. I detected you may be feeling {robot_state.current_emotion}."
            speaker.speak(greeting)
            lcd.show_text(greeting)
            print(f"Luna says: {greeting}")
            state_machine.transition("start_listening")
            robot_state.mode = state_machine.state.value
            engaged = True

        if state_machine.state == RobotMode.LISTEN:
            if not speech_input_started:
                speech_input.start_listening()
                speech_input_started = True

            heard = speech_input.transcribe_once()
            if heard:
                robot_state.heard_text = heard
                print(f"User said: {heard}")
                state_machine.transition("heard_text")
                robot_state.mode = state_machine.state.value

        if state_machine.state == RobotMode.THINK:
            turn = conversation_manager.handle_turn(
                robot_state.heard_text,
                robot_state.current_emotion,
                time.time(),
            )
            robot_state.conversation_history.append(turn)
            robot_state.last_response_text = turn.assistant_text
            print(f"Route: {turn.route}")
            state_machine.transition("response_ready")
            robot_state.mode = state_machine.state.value

        if state_machine.state == RobotMode.SPEAK:
            speaker.speak(robot_state.last_response_text)
            lcd.show_text(robot_state.last_response_text)
            print(f"Luna says: {robot_state.last_response_text}")

            if "goodbye" in robot_state.last_response_text.lower():
                state_machine.transition("goodbye")
            else:
                state_machine.transition("done_speaking")

            robot_state.mode = state_machine.state.value

        if state_machine.state == RobotMode.GOODBYE:
            farewell = "Session complete. Goodbye."
            speaker.speak(farewell)
            lcd.show_text(farewell)
            servos.neutral_pose()
            print(f"Luna says: {farewell}")
            break

        time.sleep(0.1)

    speech_input.stop_listening()
    camera.close()
    print("=== Luna Continuous Tracking Simulation End ===")


if __name__ == "__main__":
    main()