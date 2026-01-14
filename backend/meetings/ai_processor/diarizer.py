from pyannote.audio import Pipeline
import logging
import torch
from django.conf import settings

logger = logging.getLogger(__name__)


class SpeakerDiarizer:
    def __init__(self, use_auth_token=None):
        if use_auth_token is None:
            use_auth_token = getattr(settings, 'HUGGINGFACE_TOKEN', None)

        if not use_auth_token:
            logger.warning("No Hugging Face token provided. Diarization may fail.")

        logger.info("Initializing Pyannote speaker diarization pipeline")

        try:
            self.pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.1",
                use_auth_token=use_auth_token
            )

            if torch.cuda.is_available():
                self.pipeline = self.pipeline.to(torch.device("cuda"))
                logger.info("Diarization pipeline loaded on GPU")
            else:
                logger.info("Diarization pipeline loaded on CPU")

        except Exception as e:
            logger.error(f"Failed to load diarization pipeline: {e}")
            raise

    def diarize(self, audio_path, num_speakers=None, min_speakers=None, max_speakers=None):
        logger.info(f"Starting speaker diarization: {audio_path}")

        params = {}
        if num_speakers is not None:
            params['num_speakers'] = num_speakers
        if min_speakers is not None:
            params['min_speakers'] = min_speakers
        if max_speakers is not None:
            params['max_speakers'] = max_speakers

        try:
            diarization = self.pipeline(audio_path, **params)

            results = []
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                results.append({
                    'start': turn.start,
                    'end': turn.end,
                    'speaker': speaker,
                    'duration': turn.end - turn.start
                })

                logger.debug(f"[{turn.start:.2f}s - {turn.end:.2f}s] {speaker}")

            unique_speakers = set([r['speaker'] for r in results])
            logger.info(f"Diarization completed: {len(results)} segments, {len(unique_speakers)} speakers")

            return results, list(unique_speakers)

        except Exception as e:
            logger.error(f"Diarization failed: {e}")
            raise

    def merge_consecutive_segments(self, diarization_results, max_gap=1.0):
        if not diarization_results:
            return []

        merged = []
        current = diarization_results[0].copy()

        for segment in diarization_results[1:]:
            if segment['speaker'] == current['speaker']:
                gap = segment['start'] - current['end']
                if gap <= max_gap:
                    current['end'] = segment['end']
                    current['duration'] = current['end'] - current['start']
                    continue

            merged.append(current)
            current = segment.copy()

        merged.append(current)

        logger.info(f"Merged {len(diarization_results)} segments into {len(merged)}")
        return merged

    def assign_speaker_to_transcript(self, transcript_segments, diarization_results):
        assigned = []

        for transcript in transcript_segments:
            t_start = transcript['start']
            t_end = transcript['end']
            t_mid = (t_start + t_end) / 2

            best_speaker = None
            max_overlap = 0

            for diar in diarization_results:
                d_start = diar['start']
                d_end = diar['end']

                overlap_start = max(t_start, d_start)
                overlap_end = min(t_end, d_end)
                overlap = max(0, overlap_end - overlap_start)

                if overlap > max_overlap:
                    max_overlap = overlap
                    best_speaker = diar['speaker']

            if best_speaker is None:
                for diar in diarization_results:
                    if diar['start'] <= t_mid <= diar['end']:
                        best_speaker = diar['speaker']
                        break

            if best_speaker is None and diarization_results:
                closest_diar = min(
                    diarization_results,
                    key=lambda d: min(abs(d['start'] - t_mid), abs(d['end'] - t_mid))
                )
                best_speaker = closest_diar['speaker']

            assigned.append({
                **transcript,
                'speaker': best_speaker or 'SPEAKER_UNKNOWN'
            })

        logger.info(f"Assigned speakers to {len(assigned)} transcript segments")
        return assigned
