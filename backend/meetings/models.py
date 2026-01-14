import uuid
from django.db import models


class Meeting(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('recording', 'Recording'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    date = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.title} - {self.date.strftime('%Y-%m-%d')}"


class Participant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name='participants')
    name = models.CharField(max_length=100)
    expected = models.BooleanField(default=True, help_text='Önceden beklenen katılımcı mı?')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        unique_together = ['meeting', 'name']

    def __str__(self):
        return f"{self.name} ({self.meeting.title})"


class Transcript(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name='transcripts')
    speaker_id = models.CharField(max_length=50, help_text='SPEAKER_00, SPEAKER_01, vb.')
    speaker_alias = models.ForeignKey(
        Participant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transcripts',
        help_text='Konuşmacının gerçek kimliği'
    )
    timestamp = models.FloatField(help_text='Saniye cinsinden zaman')
    content = models.TextField()
    start_time = models.FloatField()
    end_time = models.FloatField()
    is_edited = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['meeting', 'timestamp']
        indexes = [
            models.Index(fields=['meeting', 'timestamp']),
            models.Index(fields=['speaker_id']),
        ]

    def __str__(self):
        return f"{self.speaker_id} @ {self.timestamp}s: {self.content[:50]}"

    @property
    def formatted_timestamp(self):
        minutes = int(self.timestamp // 60)
        seconds = int(self.timestamp % 60)
        return f"{minutes:02d}:{seconds:02d}"
