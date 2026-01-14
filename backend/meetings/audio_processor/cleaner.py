import numpy as np
import noisereduce as nr
import logging
from .vad import VoiceActivityDetector
from .normalizer import AudioNormalizer

logger = logging.getLogger(__name__)


class AudioCleaner:
    def __init__(self):
        self.vad = VoiceActivityDetector(aggressiveness=3)
        self.normalizer = AudioNormalizer(target_db=-20.0)
        logger.info("AudioCleaner initialized")

    def reduce_stationary_noise(self, audio_data, sample_rate):
        try:
            reduced = nr.reduce_noise(
                y=audio_data,
                sr=sample_rate,
                stationary=True,
                prop_decrease=1.0
            )
            logger.info("Stationary noise reduction completed")
            return reduced
        except Exception as e:
            logger.error(f"Error in stationary noise reduction: {e}")
            return audio_data

    def reduce_impulse_noise(self, audio_data, sample_rate, threshold=3.0):
        audio_std = np.std(audio_data)
        audio_mean = np.mean(audio_data)

        impulse_mask = np.abs(audio_data - audio_mean) > (threshold * audio_std)

        cleaned = audio_data.copy()
        impulse_indices = np.where(impulse_mask)[0]

        for idx in impulse_indices:
            start = max(0, idx - 5)
            end = min(len(audio_data), idx + 5)

            neighbors = audio_data[start:end]
            neighbors_filtered = neighbors[~impulse_mask[start:end]]

            if len(neighbors_filtered) > 0:
                cleaned[idx] = np.median(neighbors_filtered)

        logger.info(f"Impulse noise reduction: {len(impulse_indices)} impulses removed")
        return cleaned

    def apply_vad_filter(self, audio_data, sample_rate):
        try:
            filtered = self.vad.filter_non_speech(
                audio_data,
                sample_rate,
                min_speech_duration=0.3
            )
            logger.info("VAD filtering completed")
            return filtered
        except Exception as e:
            logger.error(f"Error in VAD filtering: {e}")
            return audio_data

    def clean_audio(self, audio_data, sample_rate=16000):
        logger.info(f"Starting audio cleaning pipeline (sample_rate={sample_rate})")

        original_rms = np.sqrt(np.mean(audio_data**2))
        logger.info(f"Original RMS: {original_rms:.4f}")

        audio_data = self.reduce_stationary_noise(audio_data, sample_rate)

        audio_data = self.reduce_impulse_noise(audio_data, sample_rate)

        audio_data = self.normalizer.process(audio_data, sample_rate)

        audio_data = self.apply_vad_filter(audio_data, sample_rate)

        final_rms = np.sqrt(np.mean(audio_data**2))
        logger.info(f"Final RMS: {final_rms:.4f}")
        logger.info("Audio cleaning pipeline completed")

        return audio_data

    def get_audio_stats(self, audio_data):
        rms = np.sqrt(np.mean(audio_data**2))
        peak = np.max(np.abs(audio_data))
        db_rms = 20 * np.log10(rms) if rms > 0 else -np.inf
        db_peak = 20 * np.log10(peak) if peak > 0 else -np.inf

        return {
            'rms': float(rms),
            'peak': float(peak),
            'db_rms': float(db_rms),
            'db_peak': float(db_peak),
            'duration': len(audio_data)
        }
