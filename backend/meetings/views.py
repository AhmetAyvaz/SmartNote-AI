from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Meeting, Participant, Transcript
from .serializers import (
    MeetingSerializer,
    MeetingListSerializer,
    ParticipantSerializer,
    TranscriptSerializer,
    BulkUpdateSpeakerSerializer
)


class MeetingViewSet(viewsets.ModelViewSet):
    queryset = Meeting.objects.all().prefetch_related('participants', 'transcripts')
    serializer_class = MeetingSerializer

    def get_serializer_class(self):
        if self.action == 'list':
            return MeetingListSerializer
        return MeetingSerializer

    @action(detail=True, methods=['post'])
    def add_participant(self, request, pk=None):
        meeting = self.get_object()
        serializer = ParticipantSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(meeting=meeting)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def transcripts(self, request, pk=None):
        meeting = self.get_object()
        transcripts = meeting.transcripts.all().select_related('speaker_alias')
        serializer = TranscriptSerializer(transcripts, many=True)
        return Response(serializer.data)


class ParticipantViewSet(viewsets.ModelViewSet):
    queryset = Participant.objects.all().select_related('meeting')
    serializer_class = ParticipantSerializer


class TranscriptViewSet(viewsets.ModelViewSet):
    queryset = Transcript.objects.all().select_related('meeting', 'speaker_alias')
    serializer_class = TranscriptSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        meeting_id = self.request.query_params.get('meeting_id')

        if meeting_id:
            queryset = queryset.filter(meeting_id=meeting_id)

        return queryset

    @action(detail=False, methods=['post'])
    def bulk_update_speaker(self, request):
        serializer = BulkUpdateSpeakerSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        speaker_id = serializer.validated_data['speaker_id']
        participant_id = serializer.validated_data['participant_id']

        participant = get_object_or_404(Participant, id=participant_id)

        transcripts = Transcript.objects.filter(speaker_id=speaker_id)
        updated_count = transcripts.update(speaker_alias=participant)

        return Response({
            'message': f'Updated {updated_count} transcripts',
            'updated_count': updated_count,
            'speaker_id': speaker_id,
            'participant_name': participant.name
        })

    @action(detail=True, methods=['patch'])
    def edit_content(self, request, pk=None):
        transcript = self.get_object()
        content = request.data.get('content')

        if content is None:
            return Response(
                {'error': 'Content field is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        transcript.content = content
        transcript.is_edited = True
        transcript.save()

        serializer = self.get_serializer(transcript)
        return Response(serializer.data)
