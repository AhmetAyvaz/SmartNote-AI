from faster_whisper import WhisperModel
import logging
import torch

logger = logging.getLogger(__name__)


class WhisperTranscriber:
    def __init__(self, model_size="large-v3", device=None, compute_type="float16"):
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"

        if device == "cpu":
            compute_type = "int8"

        logger.info(f"Initializing Whisper model: {model_size} on {device}")

        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type
        )

        self.device = device
        logger.info("Whisper model loaded successfully")

    def transcribe(self, audio_path, language="tr", **kwargs):
        logger.info(f"Starting transcription: {audio_path}")

        default_params = {
            'language': language,
            'vad_filter': True,
            'vad_parameters': {
                'threshold': 0.5,
                'min_speech_duration_ms': 250,
                'min_silence_duration_ms': 2000,
                'speech_pad_ms': 400,
            },
            'beam_size': 5,
            'best_of': 5,
            'temperature': [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
            'compression_ratio_threshold': 2.4,
            'log_prob_threshold': -1.0,
            'no_speech_threshold': 0.6,
        }

        default_params.update(kwargs)

        segments, info = self.model.transcribe(audio_path, **default_params)

        logger.info(f"Detected language: {info.language} (probability: {info.language_probability:.2f})")

        results = []
        for segment in segments:
            result = {
                'start': segment.start,
                'end': segment.end,
                'text': segment.text.strip(),
                'words': []
            }

            if hasattr(segment, 'words') and segment.words:
                for word in segment.words:
                    result['words'].append({
                        'word': word.word,
                        'start': word.start,
                        'end': word.end,
                        'probability': word.probability
                    })

            results.append(result)
            logger.debug(f"Segment [{segment.start:.2f}s - {segment.end:.2f}s]: {segment.text[:50]}")

        logger.info(f"Transcription completed: {len(results)} segments")
        return results, info

    def transcribe_batch(self, audio_paths, language="tr", **kwargs):
        all_results = []

        for audio_path in audio_paths:
            try:
                results, info = self.transcribe(audio_path, language=language, **kwargs)
                all_results.append({
                    'path': audio_path,
                    'segments': results,
                    'info': info,
                    'success': True
                })
            except Exception as e:
                logger.error(f"Error transcribing {audio_path}: {e}")
                all_results.append({
                    'path': audio_path,
                    'error': str(e),
                    'success': False
                })

        return all_results
