import webrtcvad
import numpy as np
import logging

logger = logging.getLogger(__name__)


class VoiceActivityDetector:
    def __init__(self, aggressiveness=3, frame_duration_ms=30):
        self.vad = webrtcvad.Vad(aggressiveness)
        self.frame_duration_ms = frame_duration_ms

    def detect_speech(self, audio_data, sample_rate):
        if sample_rate not in [8000, 16000, 32000, 48000]:
            raise ValueError("Sample rate must be 8000, 16000, 32000, or 48000 Hz")

        frame_length = int(sample_rate * self.frame_duration_ms / 1000.0)
        num_frames = len(audio_data) // frame_length

        speech_frames = []
        for i in range(num_frames):
            start = i * frame_length
            end = start + frame_length
            frame = audio_data[start:end]

            if len(frame) < frame_length:
                break

            frame_bytes = (frame * 32767).astype(np.int16).tobytes()

            try:
                is_speech = self.vad.is_speech(frame_bytes, sample_rate)
                speech_frames.append((i, is_speech))
            except Exception as e:
                logger.warning(f"VAD error on frame {i}: {e}")
                speech_frames.append((i, False))

        return speech_frames

    def filter_non_speech(self, audio_data, sample_rate, min_speech_duration=0.3):
        speech_frames = self.detect_speech(audio_data, sample_rate)
        frame_length = int(sample_rate * self.frame_duration_ms / 1000.0)

        filtered_audio = np.zeros_like(audio_data)
        speech_mask = np.array([frame[1] for frame in speech_frames])

        min_frames = int(min_speech_duration * 1000 / self.frame_duration_ms)
        for i, is_speech in enumerate(speech_mask):
            if is_speech:
                start = i * frame_length
                end = min(start + frame_length, len(audio_data))
                filtered_audio[start:end] = audio_data[start:end]

        return filtered_audio
