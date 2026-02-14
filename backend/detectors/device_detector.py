# from ultralytics import YOLO
# from collections import deque

# # Load YOLO model once
# model = YOLO("yolov8n.pt")

# # COCO class
# PHONE_CLASS = 67

# # Tuned thresholds
# CONF_TH = 0.45
# MIN_AREA_RATIO = 0.001

# # Temporal smoothing
# HISTORY_SIZE = 5          # number of recent frames
# MIN_DETECTIONS = 2        # phone must appear in >=2 frames

# phone_history = deque(maxlen=HISTORY_SIZE)


# def detect_electronic_device(frame):
#     """
#     Stable phone detection using temporal consistency.
#     Returns:
#         True if phone detected consistently
#     """
#     h, w, _ = frame.shape
#     frame_area = h * w

#     detected_this_frame = False

#     results = model(frame, verbose=False)

#     for r in results:
#         if r.boxes is None:
#             continue

#         for box, cls, conf in zip(r.boxes.xyxy, r.boxes.cls, r.boxes.conf):
#             if int(cls) != PHONE_CLASS:
#                 continue

#             if float(conf) < CONF_TH:
#                 continue

#             x1, y1, x2, y2 = map(int, box)
#             box_area = (x2 - x1) * (y2 - y1)

#             if box_area / frame_area >= MIN_AREA_RATIO:
#                 detected_this_frame = True
#                 break

#     phone_history.append(detected_this_frame)

#     # Require detection in multiple frames
#     return phone_history.count(True) >= MIN_DETECTIONS




from ultralytics import YOLO
from collections import deque

# ---------------- YOLO INIT ----------------
model = YOLO("yolov8n.pt")

# COCO class for mobile phone
PHONE_CLASS = 67

# Tuned thresholds (REALISTIC)
CONF_TH = 0.40
MIN_AREA_RATIO = 0.0006   # allow very small phones

# Temporal smoothing
HISTORY_SIZE = 7          # frames
MIN_DETECTIONS = 2        # must appear in 2 frames

phone_history = deque(maxlen=HISTORY_SIZE)


def detect_electronic_device(frame):
    """
    Robust mobile phone detection with temporal stability.
    Returns:
        True if phone detected consistently
    """
    h, w, _ = frame.shape
    frame_area = h * w

    detected = False

    results = model(frame, verbose=False)

    for r in results:
        if r.boxes is None:
            continue

        for box, cls, conf in zip(r.boxes.xyxy, r.boxes.cls, r.boxes.conf):
            if int(cls) != PHONE_CLASS:
                continue

            if float(conf) < CONF_TH:
                continue

            x1, y1, x2, y2 = map(int, box)
            box_area = max(0, (x2 - x1) * (y2 - y1))

            # Accept very small phones
            if box_area / frame_area >= MIN_AREA_RATIO:
                detected = True
                break

    phone_history.append(detected)

    # Trigger only if phone appears multiple times
    return phone_history.count(True) >= MIN_DETECTIONS
