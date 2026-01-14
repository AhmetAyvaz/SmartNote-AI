from rest_framework import serializers
from .models import Meeting, Participant, Transcript


class ParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participant
        fields = ['id', 'name', 'expected', 'created_at']
        read_only_fields = ['id', 'created_at']


class TranscriptSerializer(serializers.ModelSerializer):
    formatted_timestamp = serializers.ReadOnlyField()
    speaker_alias_name = serializers.CharField(source='speaker_alias.name', read_only=True, allow_null=True)

    class Meta:
        model = Transcript
        fields = [
            'id', 'speaker_id', 'speaker_alias', 'speaker_alias_name',
            'timestamp', 'formatted_timestamp', 'content',
            'start_time', 'end_time', 'is_edited', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'formatted_timestamp']


class MeetingSerializer(serializers.ModelSerializer):
    participants = ParticipantSerializer(many=True, read_only=True)
    transcripts = TranscriptSerializer(many=True, read_only=True)
    participants_count = serializers.SerializerMethodField()
    transcripts_count = serializers.SerializerMethodField()

    class Meta:
        model = Meeting
        fields = [
            'id', 'title', 'date', 'status',
            'participants', 'transcripts',
            'participants_count', 'transcripts_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_participants_count(self, obj):
        return obj.participants.count()

    def get_transcripts_count(self, obj):
        return obj.transcripts.count()


class MeetingListSerializer(serializers.ModelSerializer):
    participants_count = serializers.SerializerMethodField()
    transcripts_count = serializers.SerializerMethodField()

    class Meta:
        model = Meeting
        fields = [
            'id', 'title', 'date', 'status',
            'participants_count', 'transcripts_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_participants_count(self, obj):
        return obj.participants.count()

    def get_transcripts_count(self, obj):
        return obj.transcripts.count()


class BulkUpdateSpeakerSerializer(serializers.Serializer):
    speaker_id = serializers.CharField(required=True)
    participant_id = serializers.UUIDField(required=True)
