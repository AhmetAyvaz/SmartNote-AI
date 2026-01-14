from django.contrib import admin
from .models import Meeting, Participant, Transcript


@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'status', 'created_at']
    list_filter = ['status', 'date']
    search_fields = ['title']


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ['name', 'meeting', 'expected']
    list_filter = ['expected']
    search_fields = ['name', 'meeting__title']


@admin.register(Transcript)
class TranscriptAdmin(admin.ModelAdmin):
    list_display = ['meeting', 'speaker_id', 'speaker_alias', 'timestamp', 'content_preview']
    list_filter = ['meeting', 'speaker_id', 'is_edited']
    search_fields = ['content']

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'
