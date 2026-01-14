from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'meetings', views.MeetingViewSet, basename='meeting')
router.register(r'participants', views.ParticipantViewSet, basename='participant')
router.register(r'transcripts', views.TranscriptViewSet, basename='transcript')

urlpatterns = [
    path('', include(router.urls)),
]
