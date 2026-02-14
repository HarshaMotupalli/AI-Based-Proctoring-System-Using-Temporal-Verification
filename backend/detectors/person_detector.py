# from ultralytics import YOLO

# # Load YOLO model once
# model = YOLO("yolov8n.pt")

# PERSON_CLASS = 0
# PERSON_CONF_TH = 0.5
# MIN_PERSON_AREA = 0.02  # 2% of frame


# def detect_persons(frame):
#     """
#     Detects number of persons in the frame.
#     Returns:
#         persons (int)
#     """
#     h, w, _ = frame.shape
#     frame_area = h * w

#     persons = 0

#     results = model(frame, verbose=False)

#     for r in results:
#         if r.boxes is None:
#             continue

#         for box, cls, conf in zip(r.boxes.xyxy, r.boxes.cls, r.boxes.conf):
#             if int(cls) != PERSON_CLASS:
#                 continue

#             if float(conf) < PERSON_CONF_TH:
#                 continue

#             x1, y1, x2, y2 = map(int, box)
#             box_area = (x2 - x1) * (y2 - y1)

#             if box_area / frame_area >= MIN_PERSON_AREA:
#                 persons += 1

#     return persons



from ultralytics import YOLO
from collections import deque

# ---------------- YOLO INIT ----------------
model = YOLO("yolov8n.pt")

PERSON_CLASS = 0
PERSON_CONF_TH = 0.45

# Allow slightly smaller persons (far camera)
MIN_PERSON_AREA = 0.015   # 1.5% of frame

# Stability buffer
PERSON_HISTORY = 5
person_history = deque(maxlen=PERSON_HISTORY)


def detect_persons(frame):
    """
    Detect number of persons with short-term stability.
    Returns:
        persons (int)
    """
    h, w, _ = frame.shape
    frame_area = h * w

    persons = 0

    results = model(frame, verbose=False)

    for r in results:
        if r.boxes is None:
            continue

        for box, cls, conf in zip(r.boxes.xyxy, r.boxes.cls, r.boxes.conf):
            if int(cls) != PERSON_CLASS:
                continue
            if float(conf) < PERSON_CONF_TH:
                continue

            x1, y1, x2, y2 = map(int, box)
            box_area = (x2 - x1) * (y2 - y1)

            if box_area / frame_area >= MIN_PERSON_AREA:
                persons += 1

    # ---- Stability smoothing ----
    person_history.append(persons)

    # Use maximum count over recent frames
    return max(person_history)
