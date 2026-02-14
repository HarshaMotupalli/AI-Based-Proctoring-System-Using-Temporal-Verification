# # backend/main.py

# import time
# import cv2

# from .detectors.person_detector import detect_persons
# from .detectors.device_detector import detect_electronic_device
# from .detectors.gaze_detector import detect_head_pose
# from .detectors.audio_detector import AudioDetector
# from .temporal.temporal_verifier import TemporalVerifier
# from .utils.logger import log_violation
# from .config import (
#     MAX_ALLOWED_PERSONS,
#     WARNING_TIME_SECONDS,
#     VIOLATION_TIME_SECONDS
# )

# # ======================================================
# # BASIC CONFIGURATION
# # ======================================================

# USER_ID = "student_01"

# YOLO_INTERVAL = 0.5
# AUDIO_INTERVAL = 5.0
# FRAME_SKIP = 2

# last_yolo_time = 0
# last_audio_time = 0
# frame_count = 0

# last_persons = 1
# last_device = False
# last_audio_flag = False

# verifier = TemporalVerifier(
#     warning_time=WARNING_TIME_SECONDS,
#     violation_time=VIOLATION_TIME_SECONDS
# )

# # ⚠ Use LISTS for stable UI (NO flicker)
# warning_events = []
# violation_events = []

# DISPLAY_DURATION = 5.0  # seconds to show messages

# # ======================================================
# # HELPER FUNCTION (VERY IMPORTANT)
# # ======================================================

# def update_event(event_list, message, active):
#     """
#     Adds messages with timestamp when active, doesn't remove immediately.
#     """
#     if active:
#         # check if already exists and recent
#         now = time.time()
#         exists = any(item['msg'] == message and now - item['time'] < DISPLAY_DURATION for item in event_list)
#         if not exists:
#             event_list.append({'msg': message, 'time': now})

# # ======================================================
# # CAMERA & AUDIO INITIALIZATION
# # ======================================================

# cap = cv2.VideoCapture(0)
# cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
# cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# audio_detector = AudioDetector()

# # ======================================================
# # MAIN LOOP
# # ======================================================

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     frame_count += 1
#     now = time.time()

#     # ---------- FRAME SKIP ----------
#     if frame_count % FRAME_SKIP != 0:
#         cv2.imshow("FairWatch AI Proctoring", frame)
#         if cv2.waitKey(1) & 0xFF == 27:
#             break
#         continue

#     # ---------- PERSON & DEVICE ----------
#     if now - last_yolo_time >= YOLO_INTERVAL:
#         persons = detect_persons(frame)
#         device_present = detect_electronic_device(frame)
#         last_persons = persons
#         last_device = device_present
#         last_yolo_time = now
#     else:
#         persons = last_persons
#         device_present = last_device

#     # ---------- MULTIPLE PERSON ----------
#     status = verifier.check(USER_ID, "MULTI_PERSON", persons > MAX_ALLOWED_PERSONS)

#     update_event(
#         warning_events,
#         "Multiple persons suspected in exam area",
#         status == "WARNING"
#     )

#     update_event(
#         violation_events,
#         "More than one person detected in the exam area",
#         status == "VIOLATION"
#     )

#     if status == "VIOLATION":
#         log_violation(USER_ID, "Multiple persons detected")

#     # ---------- ELECTRONIC DEVICE ----------
#     status = verifier.check(USER_ID, "DEVICE", device_present)

#     update_event(
#         warning_events,
#         "Electronic device suspected",
#         status == "WARNING"
#     )

#     update_event(
#         violation_events,
#         "Unauthorized mobile or electronic device detected",
#         status == "VIOLATION"
#     )

#     if status == "VIOLATION":
#         log_violation(USER_ID, "Electronic device detected")

#     # ---------- GAZE / HEAD / FACE ----------
#     pose = detect_head_pose(frame)

#     eye_flag = pose in ["LEFT_LOOK", "RIGHT_LOOK", "UP_LOOK", "DOWN_LOOK"]
#     head_flag = pose == "HEAD_TURN"
#     face_flag = pose == "NO_FACE"

#     # ---- Eye gaze
#     status = verifier.check(USER_ID, "EYE_GAZE", eye_flag)

#     update_event(
#         warning_events,
#         "Candidate is looking away from the screen",
#         status == "WARNING"
#     )

#     update_event(
#         violation_events,
#         "Candidate repeatedly looked away from the screen",
#         status == "VIOLATION"
#     )

#     if status == "VIOLATION":
#         log_violation(USER_ID, "Looking away (eyes)")

#     # ---- Head turn
#     status = verifier.check(USER_ID, "HEAD_TURN", head_flag)

#     update_event(
#         violation_events,
#         "Candidate turned head away for extended time",
#         status == "VIOLATION"
#     )

#     if status == "VIOLATION":
#         log_violation(USER_ID, "Head turned away")

#     # ---- Face missing
#     status = verifier.check(USER_ID, "NO_FACE", face_flag)

#     update_event(
#         warning_events,
#         "Face partially missing from camera view",
#         status == "WARNING"
#     )

#     update_event(
#         violation_events,
#         "Candidate face not visible to the camera",
#         status == "VIOLATION"
#     )

#     if status == "VIOLATION":
#         log_violation(USER_ID, "Face not visible")

#     # ---------- AUDIO ----------
#     if now - last_audio_time >= AUDIO_INTERVAL:
#         last_audio_flag = audio_detector.detect()
#         last_audio_time = now

#     status = verifier.check(USER_ID, "AUDIO", last_audio_flag)

#     update_event(
#         warning_events,
#         "Suspicious background audio detected",
#         status == "WARNING"
#     )

#     update_event(
#         violation_events,
#         "Continuous suspicious background audio detected",
#         status == "VIOLATION"
#     )

#     if status == "VIOLATION":
#         log_violation(USER_ID, "Suspicious audio")

# # ==================================================
# # CLEAN EXPIRED MESSAGES
# # ==================================================

#     now = time.time()
#     warning_events = [item for item in warning_events if now - item['time'] < DISPLAY_DURATION]
#     violation_events = [item for item in violation_events if now - item['time'] < DISPLAY_DURATION]

# # ==================================================
# # UI DISPLAY
# # ==================================================

#     h, w, _ = frame.shape

#     # ---------- TITLE (TOP CENTER) ----------
#     title = "FAIRWATCH-AI ONLINE PROCTORING SYSTEM"
#     font = cv2.FONT_HERSHEY_SIMPLEX
#     scale = 0.9
#     thickness = 2

#     (tw, _), _ = cv2.getTextSize(title, font, scale, thickness)
#     cv2.putText(
#         frame,
#         title,
#         ((w - tw) // 2, 40),
#         font,
#         scale,
#         (0, 255, 255),
#         thickness
#     )

#     # ---------- RIGHT SIDE PANEL ----------
#     panel_width = 360
#     panel_x1 = w - panel_width - 10
#     panel_y1 = 70
#     panel_x2 = w - 10
#     panel_y2 = h - 10

#     # Draw background panel (solid, stable)
#     cv2.rectangle(
#         frame,
#         (panel_x1, panel_y1),
#         (panel_x2, panel_y2),
#         (20, 20, 20),   # dark background
#         -1
#     )

#     # ---------- PANEL HEADERS ----------
#     cv2.putText(
#         frame,
#         "CHEATING / VIOLATIONS",
#         (panel_x1 + 10, panel_y1 + 30),
#         font,
#         0.6,
#         (0, 0, 255),
#         2
#     )

#     cv2.putText(
#         frame,
#         "SUSPICIOUS ACTIVITY",
#         (panel_x1 + 10, panel_y1 + 160),
#         font,
#         0.6,
#         (0, 255, 255),
#         2
#     )

#     # ---------- VIOLATION MESSAGES ----------
#     vy = panel_y1 + 60
#     for item in violation_events[:4]:   # max 4 lines (stable)
#         cv2.putText(
#             frame,
#             f"❌ {item['msg']}",
#             (panel_x1 + 10, vy),
#             font,
#             0.55,
#             (0, 0, 255),
#             2
#         )
#         vy += 28

#     # ---------- WARNING MESSAGES ----------
#     wy = panel_y1 + 190
#     for item in warning_events[:4]:     # max 4 lines
#         cv2.putText(
#             frame,
#             f"⚠ {item['msg']}",
#             (panel_x1 + 10, wy),
#             font,
#             0.55,
#             (0, 255, 255),
#             2
#         )
#         wy += 28

#     cv2.imshow("FairWatch AI Proctoring", frame)

#     if cv2.waitKey(1) & 0xFF == 27:
#         break

# # ==================================================
# # CLEANUP
# # ==================================================
# cap.release()
# cv2.destroyAllWindows() 
# audio_detector.terminate()



import time
import cv2

from backend.detectors.person_detector import detect_persons
from backend.detectors.device_detector import detect_electronic_device
from backend.detectors.gaze_detector import detect_head_pose
from backend.detectors.audio_detector import AudioDetector
from backend.temporal.temporal_verifier import TemporalVerifier
from backend.utils.logger import log_violation
from backend.config import (
    MAX_ALLOWED_PERSONS,
    WARNING_TIME_SECONDS,
    VIOLATION_TIME_SECONDS
)

# ======================================================
# CONFIGURATION
# ======================================================

USER_ID = "student_01"

YOLO_INTERVAL = 0.8
AUDIO_INTERVAL = 5.0
FRAME_SKIP = 2
STARTUP_GRACE_TIME = 2.0
DISPLAY_HOLD_TIME = 4.0   # keeps text stable (no flicker)

# ======================================================
# STATE
# ======================================================

last_yolo_time = 0
last_audio_time = 0
frame_count = 0
start_time = time.time()

last_persons = 1
last_device = False
last_audio_flag = False

verifier = TemporalVerifier(
    warning_time=WARNING_TIME_SECONDS,
    violation_time=VIOLATION_TIME_SECONDS
)

warnings = []
violations = []

# ======================================================
# UI HELPERS (CRITICAL)
# ======================================================

def add_event(buffer, message):
    now = time.time()
    for e in buffer:
        if e["msg"] == message:
            e["time"] = now
            return
    buffer.append({"msg": message, "time": now})


def cleanup(buffer):
    now = time.time()
    return [e for e in buffer if now - e["time"] < DISPLAY_HOLD_TIME]

# ======================================================
# CAMERA & AUDIO
# ======================================================

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

audio_detector = AudioDetector()

# ======================================================
# MAIN LOOP
# ======================================================

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1
    now = time.time()

    # -------- Smooth camera --------
    if frame_count % FRAME_SKIP != 0:
        pass

    # -------- YOLO --------
    if now - last_yolo_time >= YOLO_INTERVAL:
        last_persons = detect_persons(frame)
        last_device = detect_electronic_device(frame)
        last_yolo_time = now

    # -------- Audio --------
    if now - last_audio_time >= AUDIO_INTERVAL:
        last_audio_flag = audio_detector.detect()
        last_audio_time = now

    # -------- Ignore startup --------
    if now - start_time >= STARTUP_GRACE_TIME:

        # MULTIPLE PERSON
        status = verifier.check(
            USER_ID, "MULTI_PERSON",
            last_persons > MAX_ALLOWED_PERSONS
        )
        if status == "WARNING":
            add_event(warnings, "More than one person suspected")
        elif status == "VIOLATION":
            add_event(violations, "Multiple persons detected")
            log_violation(USER_ID, "Multiple persons detected")

        # ELECTRONIC DEVICE
        status = verifier.check(USER_ID, "DEVICE", last_device)
        if status == "WARNING":
            add_event(warnings, "Electronic device suspected")
        elif status == "VIOLATION":
            add_event(violations, "Unauthorized electronic device used")
            log_violation(USER_ID, "Electronic device detected")

        # GAZE / HEAD / FACE
        pose = detect_head_pose(frame)

        status = verifier.check(
            USER_ID, "EYE_GAZE",
            pose in ["LEFT_LOOK", "RIGHT_LOOK", "UP_LOOK", "DOWN_LOOK"]
        )
        if status == "WARNING":
            add_event(warnings, "Looking away from screen")
        elif status == "VIOLATION":
            add_event(violations, "Repeatedly looking away from screen")
            log_violation(USER_ID, "Looking away")

        status = verifier.check(USER_ID, "HEAD_TURN", pose == "HEAD_TURN")
        if status == "VIOLATION":
            add_event(violations, "Head turned away for long duration")
            log_violation(USER_ID, "Head turned away")

        status = verifier.check(USER_ID, "NO_FACE", pose == "NO_FACE")
        if status == "WARNING":
            add_event(warnings, "Face partially not visible")
        elif status == "VIOLATION":
            add_event(violations, "Face not visible to camera")
            log_violation(USER_ID, "Face not visible")

        # AUDIO
        status = verifier.check(USER_ID, "AUDIO", last_audio_flag)
        if status == "WARNING":
            add_event(warnings, "Suspicious background sound")
        elif status == "VIOLATION":
            add_event(violations, "Continuous suspicious audio detected")
            log_violation(USER_ID, "Suspicious audio")

    # -------- Clean buffers --------
    warnings = cleanup(warnings)
    violations = cleanup(violations)

    # ==================================================
    # UI DRAW (PLAIN TEXT, NO BACKGROUND)
    # ==================================================

    h, w, _ = frame.shape

    # TITLE (TOP CENTER)
    title = "FAIRWATCH-AI ONLINE PROCTORING SYSTEM"
    (tw, _), _ = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 2)
    cv2.putText(frame, title, ((w - tw) // 2, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)

    # CHEATING (BOTTOM RIGHT)
    y = h - 20
    for v in violations:
        cv2.putText(frame, f"❌ {v['msg']}",
                    (int(w * 0.55), y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        y -= 28

    # SUSPICIOUS (ABOVE CHEATING)
    for wmsg in warnings:
        cv2.putText(frame, f"⚠ {wmsg['msg']}",
                    (int(w * 0.55), y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        y -= 28

    cv2.imshow("FairWatch AI Proctoring", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

# ======================================================
# CLEANUP
# ======================================================

audio_detector.close()
cap.release()
cv2.destroyAllWindows()





