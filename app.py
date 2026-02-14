# import time
# import cv2
# import streamlit as st

# from backend.temporal.temporal_verifier import TemporalVerifier
# from backend.detectors.person_detector import detect_persons
# from backend.detectors.device_detector import detect_electronic_device
# from backend.detectors.gaze_detector import detect_head_pose
# from backend.detectors.audio_detector import AudioDetector
# from backend.utils.logger import log_violation
# from backend.config import (
#     MAX_ALLOWED_PERSONS,
#     WARNING_TIME_SECONDS,
#     VIOLATION_TIME_SECONDS
# )

# # ======================================================
# # STREAMLIT CONFIG
# # ======================================================

# st.set_page_config(page_title="FairWatch AI Proctoring", layout="wide")

# st.markdown(
#     "<h1 style='text-align:center;color:#f5c542;'>"
#     "FAIRWATCH-AI ONLINE PROCTORING SYSTEM</h1>",
#     unsafe_allow_html=True
# )

# USER_ID = "student_01"

# YOLO_INTERVAL = 0.7
# AUDIO_INTERVAL = 5.0
# STARTUP_GRACE_TIME = 2.0
# DISPLAY_HOLD_TIME = 4.0

# # ======================================================
# # SESSION STATE INIT
# # ======================================================

# if "initialized" not in st.session_state:
#     st.session_state.initialized = True

#     st.session_state.cap = cv2.VideoCapture(0)
#     st.session_state.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
#     st.session_state.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

#     st.session_state.audio_detector = AudioDetector()
#     st.session_state.verifier = TemporalVerifier(
#         warning_time=WARNING_TIME_SECONDS,
#         violation_time=VIOLATION_TIME_SECONDS
#     )

#     st.session_state.start_time = time.time()
#     st.session_state.last_yolo_time = 0
#     st.session_state.last_audio_time = 0

#     st.session_state.last_persons = 1
#     st.session_state.last_device = False
#     st.session_state.last_audio_flag = False

#     st.session_state.warnings = []
#     st.session_state.violations = []

# # ======================================================
# # HELPERS (NO FLICKER)
# # ======================================================

# def add_event(event_list, message):
#     now = time.time()
#     for e in event_list:
#         if e["msg"] == message:
#             e["time"] = now
#             return
#     event_list.append({"msg": message, "time": now})


# def cleanup(event_list):
#     now = time.time()
#     return [e for e in event_list if now - e["time"] < DISPLAY_HOLD_TIME]

# # ======================================================
# # UI LAYOUT
# # ======================================================

# left_col, right_col = st.columns([2, 1])
# video_box = left_col.empty()

# right_col.subheader("⚠ Suspicious Activities")
# warn_box = right_col.empty()

# right_col.subheader("❌ Cheating / Violations")
# vio_box = right_col.empty()

# # ======================================================
# # SINGLE FRAME EXECUTION (CRITICAL)
# # ======================================================

# ret, frame = st.session_state.cap.read()
# if not ret:
#     st.error("Camera not accessible")
#     st.stop()

# now = time.time()
# startup_ignore = (now - st.session_state.start_time) < STARTUP_GRACE_TIME

# # ---------------- YOLO ----------------
# if now - st.session_state.last_yolo_time >= YOLO_INTERVAL:
#     st.session_state.last_persons = detect_persons(frame)
#     st.session_state.last_device = detect_electronic_device(frame)
#     st.session_state.last_yolo_time = now

# # ---------------- AUDIO ----------------
# if now - st.session_state.last_audio_time >= AUDIO_INTERVAL:
#     st.session_state.last_audio_flag = st.session_state.audio_detector.detect()
#     st.session_state.last_audio_time = now

# # ======================================================
# # MULTIPLE PERSON
# # ======================================================

# status = st.session_state.verifier.check(
#     USER_ID,
#     "MULTI_PERSON",
#     st.session_state.last_persons > MAX_ALLOWED_PERSONS and not startup_ignore
# )

# if status == "WARNING":
#     add_event(st.session_state.warnings, "More than one person suspected")
# elif status == "VIOLATION":
#     add_event(st.session_state.violations, "Multiple persons detected")
#     log_violation(USER_ID, "Multiple persons detected")

# # ======================================================
# # ELECTRONIC DEVICE
# # ======================================================

# status = st.session_state.verifier.check(
#     USER_ID,
#     "DEVICE",
#     st.session_state.last_device and not startup_ignore
# )

# if status == "WARNING":
#     add_event(st.session_state.warnings, "Possible electronic device")
# elif status == "VIOLATION":
#     add_event(st.session_state.violations, "Unauthorized electronic device")
#     log_violation(USER_ID, "Electronic device detected")

# # ======================================================
# # GAZE / FACE
# # ======================================================

# pose = detect_head_pose(frame)

# eye_away = pose in ["LEFT_LOOK", "RIGHT_LOOK", "UP_LOOK", "DOWN_LOOK"]
# head_turn = pose == "HEAD_TURN"
# no_face = pose == "NO_FACE"

# status = st.session_state.verifier.check(
#     USER_ID, "EYE_GAZE", eye_away and not startup_ignore
# )

# if status == "WARNING":
#     add_event(st.session_state.warnings, "Looking away from screen")
# elif status == "VIOLATION":
#     add_event(st.session_state.violations, "Repeated looking away")
#     log_violation(USER_ID, "Looking away")

# status = st.session_state.verifier.check(
#     USER_ID, "HEAD_TURN", head_turn and not startup_ignore
# )

# if status == "VIOLATION":
#     add_event(st.session_state.violations, "Head turned away")
#     log_violation(USER_ID, "Head turned")

# status = st.session_state.verifier.check(
#     USER_ID, "NO_FACE", no_face and not startup_ignore
# )

# if status == "WARNING":
#     add_event(st.session_state.warnings, "Face partially outside view")
# elif status == "VIOLATION":
#     add_event(st.session_state.violations, "Face not visible")
#     log_violation(USER_ID, "Face not visible")

# # ======================================================
# # AUDIO
# # ======================================================

# status = st.session_state.verifier.check(
#     USER_ID, "AUDIO", st.session_state.last_audio_flag and not startup_ignore
# )

# if status == "WARNING":
#     add_event(st.session_state.warnings, "Suspicious background sound")
# elif status == "VIOLATION":
#     add_event(st.session_state.violations, "Continuous suspicious audio")
#     log_violation(USER_ID, "Suspicious audio")

# # ======================================================
# # CLEAN EVENTS
# # ======================================================

# st.session_state.warnings = cleanup(st.session_state.warnings)
# st.session_state.violations = cleanup(st.session_state.violations)

# # ======================================================
# # DISPLAY
# # ======================================================

# frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
# video_box.image(frame_rgb, channels="RGB")

# warn_box.warning(
#     "\n".join(e["msg"] for e in st.session_state.warnings)
#     if st.session_state.warnings else "No suspicious activity"
# )

# vio_box.error(
#     "\n".join(e["msg"] for e in st.session_state.violations)
#     if st.session_state.violations else "No cheating detected"
# )

# # Auto refresh (≈25 FPS)
# time.sleep(0.04)
# st.rerun()


import time
import cv2
import streamlit as st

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
# STREAMLIT PAGE CONFIG
# ======================================================

st.set_page_config(
    page_title="FairWatch AI Proctoring",
    layout="wide"
)

st.markdown(
    "<h1 style='text-align:center;color:#f5c542;'>"
    "FAIRWATCH-AI ONLINE PROCTORING SYSTEM</h1>",
    unsafe_allow_html=True
)

USER_ID = "student_01"

# ======================================================
# PERFORMANCE & TIMING
# ======================================================

YOLO_INTERVAL = 0.6          # YOLO is heavy → throttle
AUDIO_INTERVAL = 5.0
STARTUP_GRACE_TIME = 2.0    # ignore false alerts at start
DISPLAY_HOLD_TIME = 4.0     # keep messages stable

# ======================================================
# SESSION STATE INITIALIZATION
# ======================================================

if "initialized" not in st.session_state:
    st.session_state.initialized = True

    # Camera (opened ONCE)
    st.session_state.cap = cv2.VideoCapture(0)
    st.session_state.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    st.session_state.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    # Core modules
    st.session_state.audio_detector = AudioDetector()
    st.session_state.verifier = TemporalVerifier(
        warning_time=WARNING_TIME_SECONDS,
        violation_time=VIOLATION_TIME_SECONDS
    )

    # Timers
    st.session_state.start_time = time.time()
    st.session_state.last_yolo_time = 0
    st.session_state.last_audio_time = 0

    # Cached detections
    st.session_state.last_persons = 1
    st.session_state.last_device = False
    st.session_state.last_audio_flag = False

    # UI buffers (NO flicker)
    st.session_state.warnings = []
    st.session_state.violations = []

# ======================================================
# UI HELPERS (STABLE, NO FLICKER)
# ======================================================

def push_event(buffer, text):
    """Keep message alive without blinking"""
    now = time.time()
    for e in buffer:
        if e["text"] == text:
            e["time"] = now
            return
    buffer.append({"text": text, "time": now})


def cleanup(buffer):
    now = time.time()
    return [b for b in buffer if now - b["time"] < DISPLAY_HOLD_TIME]

# ======================================================
# UI LAYOUT
# ======================================================

left_col, right_col = st.columns([2, 1])
video_box = left_col.empty()

right_col.markdown("### ❌ Cheating / Violations")
violation_box = right_col.empty()

right_col.markdown("### ⚠ Suspicious Activity")
warning_box = right_col.empty()

# ======================================================
# READ ONE FRAME (CRITICAL FOR STREAMLIT)
# ======================================================

ret, frame = st.session_state.cap.read()
if not ret:
    st.error("Camera not accessible")
    st.stop()

now = time.time()
startup_ignore = (now - st.session_state.start_time) < STARTUP_GRACE_TIME

# ======================================================
# YOLO DETECTION (THROTTLED)
# ======================================================

if now - st.session_state.last_yolo_time >= YOLO_INTERVAL:
    st.session_state.last_persons = detect_persons(frame)
    st.session_state.last_device = detect_electronic_device(frame)
    st.session_state.last_yolo_time = now

# ======================================================
# AUDIO DETECTION
# ======================================================

if now - st.session_state.last_audio_time >= AUDIO_INTERVAL:
    st.session_state.last_audio_flag = st.session_state.audio_detector.detect()
    st.session_state.last_audio_time = now

# ======================================================
# DETECTION LOGIC (TEMPORAL)
# ======================================================

if not startup_ignore:

    # ---------- MULTIPLE PERSON ----------
    status = st.session_state.verifier.check(
        USER_ID,
        "MULTI_PERSON",
        st.session_state.last_persons > MAX_ALLOWED_PERSONS
    )

    if status == "WARNING":
        push_event(st.session_state.warnings, "More than one person suspected")
    elif status == "VIOLATION":
        push_event(st.session_state.violations, "Multiple persons detected")
        log_violation(USER_ID, "Multiple persons")

    # ---------- ELECTRONIC DEVICE ----------
    status = st.session_state.verifier.check(
        USER_ID,
        "DEVICE",
        st.session_state.last_device
    )

    if status == "WARNING":
        push_event(st.session_state.warnings, "Possible electronic device usage")
    elif status == "VIOLATION":
        push_event(st.session_state.violations, "Unauthorized electronic device detected")
        log_violation(USER_ID, "Electronic device")

    # ---------- GAZE & FACE ----------
    pose = detect_head_pose(frame)

    eye_away = pose in ["LEFT_LOOK", "RIGHT_LOOK", "UP_LOOK", "DOWN_LOOK"]

    if st.session_state.verifier.check(USER_ID, "EYE_GAZE", eye_away) == "VIOLATION":
        push_event(st.session_state.violations, "Repeatedly looking away from screen")
        log_violation(USER_ID, "Looking away")

    if st.session_state.verifier.check(USER_ID, "HEAD_TURN", pose == "HEAD_TURN") == "VIOLATION":
        push_event(st.session_state.violations, "Head turned away for long duration")
        log_violation(USER_ID, "Head turned")

    if st.session_state.verifier.check(USER_ID, "NO_FACE", pose == "NO_FACE") == "VIOLATION":
        push_event(st.session_state.violations, "Face not visible to camera")
        log_violation(USER_ID, "Face missing")

    # ---------- AUDIO ----------
    if st.session_state.verifier.check(USER_ID, "AUDIO", st.session_state.last_audio_flag) == "VIOLATION":
        push_event(st.session_state.violations, "Suspicious background audio detected")
        log_violation(USER_ID, "Suspicious audio")

# ======================================================
# CLEAN EXPIRED EVENTS
# ======================================================

st.session_state.warnings = cleanup(st.session_state.warnings)
st.session_state.violations = cleanup(st.session_state.violations)

# ======================================================
# DISPLAY OUTPUT
# ======================================================

frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
video_box.image(frame_rgb, channels="RGB")

if st.session_state.violations:
    violation_box.error("\n".join(v["text"] for v in st.session_state.violations))
else:
    violation_box.empty()

if st.session_state.warnings:
    warning_box.warning("\n".join(w["text"] for w in st.session_state.warnings))
else:
    warning_box.empty()

# Smooth refresh (~25 FPS)
time.sleep(0.04)
