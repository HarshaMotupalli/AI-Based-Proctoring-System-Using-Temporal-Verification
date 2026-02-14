# # import cv2
# # import mediapipe as mp
# # import numpy as np
# # from collections import deque

# # # ---------------- MEDIAPIPE INIT ----------------
# # mp_face_mesh = mp.solutions.face_mesh.FaceMesh(
# #     static_image_mode=False,
# #     max_num_faces=1,
# #     refine_landmarks=True,
# #     min_detection_confidence=0.6,
# #     min_tracking_confidence=0.6
# # )

# # LEFT_EYE = [33, 133]
# # RIGHT_EYE = [362, 263]
# # NOSE_TIP = 1

# # # ---------------- TUNED THRESHOLDS ----------------
# # EYE_DEV_TH = 0.07          # less sensitive (fix false positives)
# # HEAD_TURN_TH = 0.30        # strong head rotation only

# # SMOOTH_FRAMES = 5          # smoothing window
# # FRAME_SKIP = 2             # run mediapipe every 2 frames

# # dx_history = deque(maxlen=SMOOTH_FRAMES)
# # dy_history = deque(maxlen=SMOOTH_FRAMES)
# # frame_count = 0


# # def _eye_center(landmarks, points):
# #     xs = [landmarks[p].x for p in points]
# #     ys = [landmarks[p].y for p in points]
# #     return np.mean(xs), np.mean(ys)


# # def detect_head_pose(frame):
# #     """
# #     Stable eye-centric gaze detection.
# #     Returns:
# #     STRAIGHT | LEFT_LOOK | RIGHT_LOOK | UP_LOOK | DOWN_LOOK | HEAD_TURN | NO_FACE
# #     """

# #     global frame_count
# #     frame_count += 1

# #     # Skip frames for speed
# #     if frame_count % FRAME_SKIP != 0:
# #         return "STRAIGHT"

# #     rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
# #     result = mp_face_mesh.process(rgb)

# #     if not result.multi_face_landmarks:
# #         dx_history.clear()
# #         dy_history.clear()
# #         return "NO_FACE"

# #     landmarks = result.multi_face_landmarks[0].landmark

# #     # Eye center
# #     lx, ly = _eye_center(landmarks, LEFT_EYE)
# #     rx, ry = _eye_center(landmarks, RIGHT_EYE)

# #     eye_x = (lx + rx) / 2
# #     eye_y = (ly + ry) / 2

# #     # Nose reference
# #     nose = landmarks[NOSE_TIP]
# #     dx = eye_x - nose.x
# #     dy = eye_y - nose.y

# #     dx_history.append(dx)
# #     dy_history.append(dy)

# #     avg_dx = np.mean(dx_history)
# #     avg_dy = np.mean(dy_history)

# #     # ---------- EYE MOVEMENT (PRIMARY) ----------
# #     if avg_dx > EYE_DEV_TH:
# #         return "RIGHT_LOOK"
# #     if avg_dx < -EYE_DEV_TH:
# #         return "LEFT_LOOK"
# #     if avg_dy > EYE_DEV_TH:
# #         return "DOWN_LOOK"
# #     if avg_dy < -EYE_DEV_TH:
# #         return "UP_LOOK"

# #     # ---------- HEAD TURN (SECONDARY, STRONG ONLY) ----------
# #     if abs(nose.x - 0.5) > HEAD_TURN_TH:
# #         return "HEAD_TURN"

# #     return "STRAIGHT"

# import cv2
# import mediapipe as mp
# import numpy as np
# from collections import deque

# # ---------------- MEDIAPIPE INIT ----------------
# mp_face_mesh = mp.solutions.face_mesh.FaceMesh(
#     static_image_mode=False,
#     max_num_faces=1,
#     refine_landmarks=True,
#     min_detection_confidence=0.6,
#     min_tracking_confidence=0.6
# )

# LEFT_EYE = [33, 133]
# RIGHT_EYE = [362, 263]
# NOSE_TIP = 1

# # ---------------- THRESHOLDS ----------------
# EYE_DEV_TH = 0.07        # eye movement threshold
# HEAD_TURN_TH = 0.30      # strong head turn only

# SMOOTH_FRAMES = 5
# FRAME_SKIP = 2

# dx_history = deque(maxlen=SMOOTH_FRAMES)
# dy_history = deque(maxlen=SMOOTH_FRAMES)

# frame_count = 0
# last_pose = "STRAIGHT"


# def _eye_center(landmarks, points):
#     xs = [landmarks[p].x for p in points]
#     ys = [landmarks[p].y for p in points]
#     return np.mean(xs), np.mean(ys)


# def detect_head_pose(frame):
#     """
#     Stable gaze & head detection.

#     Returns:
#     STRAIGHT | LEFT_LOOK | RIGHT_LOOK | UP_LOOK | DOWN_LOOK | HEAD_TURN | NO_FACE
#     """

#     global frame_count, last_pose
#     frame_count += 1

#     # -------- FRAME SKIP (DO NOT CHANGE STATE) --------
#     if frame_count % FRAME_SKIP != 0:
#         return last_pose

#     rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#     result = mp_face_mesh.process(rgb)

#     if not result.multi_face_landmarks:
#         dx_history.clear()
#         dy_history.clear()
#         last_pose = "NO_FACE"
#         return last_pose

#     landmarks = result.multi_face_landmarks[0].landmark

#     # Eye centers
#     lx, ly = _eye_center(landmarks, LEFT_EYE)
#     rx, ry = _eye_center(landmarks, RIGHT_EYE)

#     eye_x = (lx + rx) / 2
#     eye_y = (ly + ry) / 2

#     nose = landmarks[NOSE_TIP]

#     dx = eye_x - nose.x
#     dy = eye_y - nose.y

#     dx_history.append(dx)
#     dy_history.append(dy)

#     # Require full history for confidence
#     if len(dx_history) < SMOOTH_FRAMES:
#         return last_pose

#     avg_dx = np.mean(dx_history)
#     avg_dy = np.mean(dy_history)

#     # -------- HEAD TURN (STRONG, PRIORITY) --------
#     if abs(nose.x - 0.5) > HEAD_TURN_TH:
#         last_pose = "HEAD_TURN"
#         return last_pose

#     # -------- EYE MOVEMENT --------
#     if avg_dx > EYE_DEV_TH:
#         last_pose = "RIGHT_LOOK"
#     elif avg_dx < -EYE_DEV_TH:
#         last_pose = "LEFT_LOOK"
#     elif avg_dy > EYE_DEV_TH:
#         last_pose = "DOWN_LOOK"
#     elif avg_dy < -EYE_DEV_TH:
#         last_pose = "UP_LOOK"
#     else:
#         last_pose = "STRAIGHT"

#     return last_pose

import cv2
import mediapipe as mp
import numpy as np
from collections import deque

# ======================================================
# MEDIAPIPE INITIALIZATION
# ======================================================

mp_face_mesh = mp.solutions.face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

LEFT_EYE = [33, 133]
RIGHT_EYE = [362, 263]
NOSE_TIP = 1

# ======================================================
# TUNED THRESHOLDS (STABLE)
# ======================================================

EYE_DEV_TH = 0.08          # stricter than before
HEAD_TURN_TH = 0.32        # only strong head turns

SMOOTH_FRAMES = 6          # stronger smoothing
FRAME_SKIP = 2             # performance boost

POSE_CONFIRM_FRAMES = 3    # pose must persist N frames

# ======================================================
# STATE
# ======================================================

dx_history = deque(maxlen=SMOOTH_FRAMES)
dy_history = deque(maxlen=SMOOTH_FRAMES)

frame_count = 0
last_pose = "STRAIGHT"
pose_buffer = deque(maxlen=POSE_CONFIRM_FRAMES)

# ======================================================
# HELPERS
# ======================================================

def _eye_center(landmarks, indices):
    xs = [landmarks[i].x for i in indices]
    ys = [landmarks[i].y for i in indices]
    return np.mean(xs), np.mean(ys)


# ======================================================
# MAIN FUNCTION
# ======================================================

def detect_head_pose(frame):
    """
    Robust gaze & head pose detection.

    Returns:
    STRAIGHT | LEFT_LOOK | RIGHT_LOOK | UP_LOOK | DOWN_LOOK | HEAD_TURN | NO_FACE
    """

    global frame_count, last_pose
    frame_count += 1

    # -------- FRAME SKIP --------
    if frame_count % FRAME_SKIP != 0:
        return last_pose

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = mp_face_mesh.process(rgb)

    # -------- NO FACE --------
    if not result.multi_face_landmarks:
        dx_history.clear()
        dy_history.clear()
        pose_buffer.clear()
        last_pose = "NO_FACE"
        return last_pose

    landmarks = result.multi_face_landmarks[0].landmark

    # Eye centers
    lx, ly = _eye_center(landmarks, LEFT_EYE)
    rx, ry = _eye_center(landmarks, RIGHT_EYE)

    eye_x = (lx + rx) / 2
    eye_y = (ly + ry) / 2

    nose = landmarks[NOSE_TIP]

    dx = eye_x - nose.x
    dy = eye_y - nose.y

    dx_history.append(dx)
    dy_history.append(dy)

    # Require full smoothing window
    if len(dx_history) < SMOOTH_FRAMES:
        return last_pose

    avg_dx = np.mean(dx_history)
    avg_dy = np.mean(dy_history)

    # -------- HEAD TURN (HIGHEST PRIORITY) --------
    if abs(nose.x - 0.5) > HEAD_TURN_TH:
        pose_buffer.append("HEAD_TURN")
    else:
        # -------- EYE MOVEMENT --------
        if avg_dx > EYE_DEV_TH:
            pose_buffer.append("RIGHT_LOOK")
        elif avg_dx < -EYE_DEV_TH:
            pose_buffer.append("LEFT_LOOK")
        elif avg_dy > EYE_DEV_TH:
            pose_buffer.append("DOWN_LOOK")
        elif avg_dy < -EYE_DEV_TH:
            pose_buffer.append("UP_LOOK")
        else:
            pose_buffer.append("STRAIGHT")

    # -------- CONFIRM POSE (ANTI-FLICKER) --------
    if len(pose_buffer) == POSE_CONFIRM_FRAMES:
        if all(p == pose_buffer[0] for p in pose_buffer):
            last_pose = pose_buffer[0]

    return last_pose
