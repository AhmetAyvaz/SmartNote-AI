import json
import asyncio
import logging
import tempfile
import os
from pathlib import Path
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.core.files.base import ContentFile
import numpy as np

from .models import Meeting, Transcript

logger = logging.getLogger(__name__)


class MeetingConsumer(AsyncWebsocketConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.meeting_id = None
        self.audio_buffer = []
        self.buffer_duration = 30
        self.sample_rate = 16000
        self.processing_lock = asyncio.Lock()

        # Lazy initialization - will be loaded when needed
        self.audio_cleaner = None
        self.transcriber = None
        self.diarizer = None
        self.ai_available = False

        logger.info("MeetingConsumer initialized")

    async def connect(self):
        self.meeting_id = self.scope['url_route']['kwargs']['meeting_id']
        self.room_group_name = f'meeting_{self.meeting_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        meeting = await self.get_meeting()
        if meeting:
            await self.update_meeting_status('recording')
            logger.info(f"WebSocket connected: meeting {self.meeting_id}")
            await self.send(text_data=json.dumps({
                'type': 'connection_established',
                'meeting_id': str(self.meeting_id)
            }))

    async def disconnect(self, close_code):
        if self.audio_buffer:
            await self.process_audio_buffer()

        await self.update_meeting_status('completed')

        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

        logger.info(f"WebSocket disconnected: meeting {self.meeting_id}")

    async def receive(self, text_data=None, bytes_data=None):
        if bytes_data:
            await self.handle_audio_data(bytes_data)
        elif text_data:
            await self.handle_text_message(text_data)

    async def handle_audio_data(self, audio_data):
        try:
            audio_array = np.frombuffer(audio_data, dtype=np.float32)

            self.audio_buffer.append(audio_array)

            buffer_size = sum(len(chunk) for chunk in self.audio_buffer)
            buffer_seconds = buffer_size / self.sample_rate

            if buffer_seconds >= self.buffer_duration:
                await self.process_audio_buffer()

        except Exception as e:
            logger.error(f"Error handling audio data: {e}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'Audio processing error: {str(e)}'
            }))

    async def handle_text_message(self, text_data):
        try:
            data = json.loads(text_data)
            message_type = data.get('type')

            if message_type == 'force_process':
                await self.process_audio_buffer()

        except Exception as e:
            logger.error(f"Error handling text message: {e}")

    async def process_audio_buffer(self):
        async with self.processing_lock:
            if not self.audio_buffer:
                return

            try:
                logger.info(f"Processing audio buffer: {len(self.audio_buffer)} chunks")

                await self.send(text_data=json.dumps({
                    'type': 'processing_start'
                }))

                # Demo mode - AI paketleri yüklü değil
                import time
                demo_segments = [
                    {
                        'speaker': 'SPEAKER_00',
                        'text': 'Merhaba, bugünkü toplantıya hoş geldiniz.',
                        'start': time.time(),
                        'end': time.time() + 3
                    },
                    {
                        'speaker': 'SPEAKER_01',
                        'text': 'Teşekkürler, bugün neler konuşacağız?',
                        'start': time.time() + 3,
                        'end': time.time() + 6
                    }
                ]

                self.audio_buffer = []

                for segment in demo_segments:
                    transcript = await self.save_transcript(
                        speaker_id=segment['speaker'],
                        content=segment['text'],
                        start_time=segment['start'],
                        end_time=segment['end']
                    )

                    await self.send(text_data=json.dumps({
                        'type': 'transcript',
                        'data': {
                            'id': str(transcript.id),
                            'speaker_id': transcript.speaker_id,
                            'content': transcript.content,
                            'timestamp': transcript.timestamp,
                            'formatted_timestamp': transcript.formatted_timestamp,
                            'start_time': transcript.start_time,
                            'end_time': transcript.end_time
                        }
                    }))

                await self.send(text_data=json.dumps({
                    'type': 'processing_complete',
                    'segments_count': len(demo_segments)
                }))

                logger.info("Demo transcript sent successfully")

            except Exception as e:
                logger.error(f"Error processing audio buffer: {e}", exc_info=True)
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'message': f'Processing error: {str(e)}'
                }))

    @database_sync_to_async
    def get_meeting(self):
        try:
            return Meeting.objects.get(id=self.meeting_id)
        except Meeting.DoesNotExist:
            return None

    @database_sync_to_async
    def update_meeting_status(self, status):
        try:
            meeting = Meeting.objects.get(id=self.meeting_id)
            meeting.status = status
            meeting.save()
            logger.info(f"Meeting {self.meeting_id} status updated to {status}")
        except Meeting.DoesNotExist:
            logger.error(f"Meeting {self.meeting_id} not found")

    @database_sync_to_async
    def save_transcript(self, speaker_id, content, start_time, end_time):
        meeting = Meeting.objects.get(id=self.meeting_id)
        transcript = Transcript.objects.create(
            meeting=meeting,
            speaker_id=speaker_id,
            content=content,
            timestamp=start_time,
            start_time=start_time,
            end_time=end_time
        )
        return transcript
