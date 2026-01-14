import numpy as np
import librosa
from scipy import signal
import logging

logger = logging.getLogger(__name__)


class AudioNormalizer:
    def __init__(self, target_db=-20.0):
        self.target_db = target_db

    def normalize_loudness(self, audio_data, sample_rate):
        if np.max(np.abs(audio_data)) == 0:
            logger.warning("Audio is silent, skipping normalization")
            return audio_data

        rms = np.sqrt(np.mean(audio_data**2))
        current_db = 20 * np.log10(rms) if rms > 0 else -np.inf

        if current_db == -np.inf:
            return audio_data

        gain_db = self.target_db - current_db
        gain_linear = 10 ** (gain_db / 20.0)

        normalized = audio_data * gain_linear
        normalized = np.clip(normalized, -1.0, 1.0)

        return normalized

    def apply_dynamic_range_compression(self, audio_data, threshold=-30.0, ratio=4.0):
        audio_db = 20 * np.log10(np.abs(audio_data) + 1e-10)

        compressed_db = np.where(
            audio_db > threshold,
            threshold + (audio_db - threshold) / ratio,
            audio_db
        )

        compressed = np.sign(audio_data) * (10 ** (compressed_db / 20.0))
        return compressed

    def remove_dc_offset(self, audio_data):
        return audio_data - np.mean(audio_data)

    def apply_highpass_filter(self, audio_data, sample_rate, cutoff_freq=80):
        nyquist = sample_rate / 2
        normalized_cutoff = cutoff_freq / nyquist

        b, a = signal.butter(4, normalized_cutoff, btype='high', analog=False)
        filtered = signal.filtfilt(b, a, audio_data)

        return filtered

    def de_reverberate(self, audio_data, sample_rate):
        stft = librosa.stft(audio_data)
        magnitude = np.abs(stft)
        phase = np.angle(stft)

        magnitude_db = librosa.amplitude_to_db(magnitude)
        noise_profile = np.percentile(magnitude_db, 5, axis=1, keepdims=True)

        mask = magnitude_db > (noise_profile + 3)
        magnitude_reduced = magnitude * mask

        audio_cleaned = librosa.istft(magnitude_reduced * np.exp(1j * phase))

        return audio_cleaned

    def process(self, audio_data, sample_rate):
        audio_data = self.remove_dc_offset(audio_data)
        audio_data = self.apply_highpass_filter(audio_data, sample_rate)
        audio_data = self.normalize_loudness(audio_data, sample_rate)
        audio_data = self.apply_dynamic_range_compression(audio_data)
        audio_data = self.de_reverberate(audio_data, sample_rate)

        return audio_data
