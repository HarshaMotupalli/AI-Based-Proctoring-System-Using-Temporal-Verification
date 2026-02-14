# import time
# from collections import defaultdict


# class TemporalVerifier:
#     """
#     Proctoring-grade temporal escalation:
#     NONE -> WARNING -> VIOLATION

#     - Short flickers do NOT reset state
#     - Continuous behavior escalates
#     - Clear reset only after sustained normal behavior
#     """

#     def __init__(self, warning_time=4, violation_time=8, reset_time=2):
#         self.warning_time = warning_time
#         self.violation_time = violation_time
#         self.reset_time = reset_time

#         # When suspicious behavior started
#         self.start_times = defaultdict(lambda: None)

#         # When behavior last seen false
#         self.last_false_times = defaultdict(lambda: None)

#         # Current state
#         self.states = defaultdict(lambda: "NONE")

#     def check(self, user_id, event, condition):
#         key = (user_id, event)
#         now = time.time()

#         if condition:
#             # If just started
#             if self.start_times[key] is None:
#                 self.start_times[key] = now

#             elapsed = now - self.start_times[key]

#             if elapsed >= self.violation_time:
#                 self.states[key] = "VIOLATION"
#             elif elapsed >= self.warning_time:
#                 self.states[key] = "WARNING"
#             else:
#                 self.states[key] = "NONE"

#             # Reset false timer
#             self.last_false_times[key] = None

#         else:
#             # Behavior stopped
#             if self.last_false_times[key] is None:
#                 self.last_false_times[key] = now

#             # Only reset if condition stayed false long enough
#             if now - self.last_false_times[key] >= self.reset_time:
#                 self.start_times[key] = None
#                 self.last_false_times[key] = None
#                 self.states[key] = "NONE"

#         return self.states[key]



import time
from collections import defaultdict


class TemporalVerifier:
    """
    Proctoring-grade temporal escalation:

    NONE → WARNING → VIOLATION

    Logic:
    - First suspicious activity → WARNING
    - Continuous suspicious activity for 5 seconds → VIOLATION
    - Short flickers do NOT reset state
    - Reset only after sustained normal behavior
    """

    def __init__(self, warning_time=1, violation_time=5, reset_time=2):
        """
        warning_time   : seconds to raise WARNING
        violation_time : seconds to raise VIOLATION
        reset_time     : seconds of clean behavior to reset
        """
        self.warning_time = warning_time
        self.violation_time = violation_time
        self.reset_time = reset_time

        self.start_times = defaultdict(lambda: None)
        self.last_false_times = defaultdict(lambda: None)
        self.states = defaultdict(lambda: "NONE")

    def check(self, user_id, event, condition):
        key = (user_id, event)
        now = time.time()

        # ---------------- SUSPICIOUS ----------------
        if condition:
            if self.start_times[key] is None:
                self.start_times[key] = now

            elapsed = now - self.start_times[key]

            if elapsed >= self.violation_time:
                self.states[key] = "VIOLATION"
            elif elapsed >= self.warning_time:
                self.states[key] = "WARNING"
            else:
                self.states[key] = "NONE"

            self.last_false_times[key] = None

        # ---------------- NORMAL ----------------
        else:
            if self.last_false_times[key] is None:
                self.last_false_times[key] = now

            if now - self.last_false_times[key] >= self.reset_time:
                self.start_times[key] = None
                self.last_false_times[key] = None
                self.states[key] = "NONE"

        return self.states[key]
