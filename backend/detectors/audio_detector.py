# import pyaudio
# import numpy as np
# import time

# # ---------------- AUDIO CONFIG ----------------
# RATE = 44100
# CHUNK = 1024
# CHANNELS = 1
# FORMAT = pyaudio.paInt16

# # Speech frequency band (Hz)
# SPEECH_LOW = 300
# SPEECH_HIGH = 3000

# # Detection tuning
# AMPLIFICATION_FACTOR = 2.2      # louder than baseline
# SPEECH_RATIO_TH = 0.45          # % energy in speech band
# CALIBRATION_TIME = 2            # seconds


# class AudioDetector:
#     def __init__(self):
#         self.audio = pyaudio.PyAudio()
#         self.stream = self.audio.open(
#             format=FORMAT,
#             channels=CHANNELS,
#             rate=RATE,
#             input=True,
#             frames_per_buffer=CHUNK
#         )

#         self.baseline = self._calibrate()

#     def _calibrate(self):
#         """
#         Learn ambient background noise level
#         """
#         rms_values = []
#         start = time.time()

#         while time.time() - start < CALIBRATION_TIME:
#             data = np.frombuffer(
#                 self.stream.read(CHUNK, exception_on_overflow=False),
#                 dtype=np.int16
#             )
#             rms = np.sqrt(np.mean(data ** 2))
#             rms_values.append(rms)

#         return np.mean(rms_values)

#     def _speech_band_ratio(self, signal):
#         """
#         Calculate proportion of energy in human speech band
#         """
#         fft = np.fft.rfft(signal)
#         freqs = np.fft.rfftfreq(len(signal), 1 / RATE)

#         total_energy = np.sum(np.abs(fft))
#         if total_energy == 0:
#             return 0

#         speech_mask = (freqs >= SPEECH_LOW) & (freqs <= SPEECH_HIGH)
#         speech_energy = np.sum(np.abs(fft[speech_mask]))

#         return speech_energy / total_energy

#     def detect(self):
#         """
#         Detect suspicious human speech-like audio
#         """
#         data = np.frombuffer(
#             self.stream.read(CHUNK, exception_on_overflow=False),
#             dtype=np.int16
#         )

#         rms = np.sqrt(np.mean(data ** 2))

#         # Ignore quiet sounds
#         if rms < self.baseline * AMPLIFICATION_FACTOR:
#             return False

#         speech_ratio = self._speech_band_ratio(data)

#         # Suspicious only if speech-like
#         return speech_ratio >= SPEECH_RATIO_TH

#     def close(self):
#         self.stream.stop_stream()
#         self.stream.close()
#         self.audio.terminate()




import pyaudio
import numpy as np
import time
from collections import deque

# ---------------- AUDIO CONFIG ----------------
RATE = 44100
CHUNK = 1024
CHANNELS = 1
FORMAT = pyaudio.paInt16

# Speech frequency band (Hz)
SPEECH_LOW = 300
SPEECH_HIGH = 3000

# Detection tuning
AMPLIFICATION_FACTOR = 2.2
SPEECH_RATIO_TH = 0.45
CALIBRATION_TIME = 2

# Stability
AUDIO_HISTORY = 6   # number of chunks
SPEECH_COUNT_TH = 3  # how many must be speech-like


class AudioDetector:
    def __init__(self):
        self.audio = pyaudio.PyAudio()
        self.stream = self.audio.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=RATE,
            input=True,
            frames_per_buffer=CHUNK
        )

        self.baseline = self._calibrate()
        self.history = deque(maxlen=AUDIO_HISTORY)

    def _calibrate(self):
        """
        Learn ambient background noise level
        """
        rms_values = []
        start = time.time()

        while time.time() - start < CALIBRATION_TIME:
            try:
                data = self.stream.read(CHUNK, exception_on_overflow=False)
            except Exception:
                continue

            signal = np.frombuffer(data, dtype=np.int16).astype(np.float32)
            rms = np.sqrt(np.mean(signal ** 2))
            rms_values.append(rms)

        return np.mean(rms_values) if rms_values else 1.0

    def _speech_band_ratio(self, signal):
        """
        Calculate proportion of energy in speech band
        """
        # Normalize signal
        if np.max(np.abs(signal)) > 0:
            signal = signal / np.max(np.abs(signal))

        fft = np.fft.rfft(signal)
        freqs = np.fft.rfftfreq(len(signal), 1 / RATE)

        total_energy = np.sum(np.abs(fft))
        if total_energy == 0:
            return 0.0

        speech_mask = (freqs >= SPEECH_LOW) & (freqs <= SPEECH_HIGH)
        speech_energy = np.sum(np.abs(fft[speech_mask]))

        return speech_energy / total_energy

    def detect(self):
        """
        Detect sustained speech-like audio (non-blocking & stable)
        """
        try:
            data = self.stream.read(CHUNK, exception_on_overflow=False)
        except Exception:
            return False

        signal = np.frombuffer(data, dtype=np.int16).astype(np.float32)
        rms = np.sqrt(np.mean(signal ** 2))

        # Ignore quiet sounds
        if rms < self.baseline * AMPLIFICATION_FACTOR:
            self.history.append(False)
            return False

        speech_ratio = self._speech_band_ratio(signal)
        is_speech = speech_ratio >= SPEECH_RATIO_TH

        self.history.append(is_speech)

        # Only suspicious if speech-like sound is consistent
        return sum(self.history) >= SPEECH_COUNT_TH

    def close(self):
        self.stream.stop_stream()
        self.stream.close()
        self.audio.terminate()
