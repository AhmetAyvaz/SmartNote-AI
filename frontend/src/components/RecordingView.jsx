import { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Circle, Square, Loader } from 'lucide-react';
import { meetingAPI } from '../services/api';
import { MeetingWebSocket } from '../services/websocket';
import { useAudioRecorder } from '../hooks/useAudioRecorder';
import TranscriptTable from './TranscriptTable';
import SpeakerAliasModal from './SpeakerAliasModal';

export default function RecordingView() {
  const { meetingId } = useParams();
  const navigate = useNavigate();

  const [meeting, setMeeting] = useState(null);
  const [transcripts, setTranscripts] = useState([]);
  const [participants, setParticipants] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isProcessing, setIsProcessing] = useState(false);
  const [duration, setDuration] = useState(0);
  const [selectedTranscript, setSelectedTranscript] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const websocketRef = useRef(null);
  const durationIntervalRef = useRef(null);

  const { isRecording, error, startRecording, stopRecording } = useAudioRecorder(
    websocketRef.current
  );

  useEffect(() => {
    loadMeeting();
    initializeWebSocket();

    return () => {
      if (websocketRef.current) {
        websocketRef.current.disconnect();
      }
      if (durationIntervalRef.current) {
        clearInterval(durationIntervalRef.current);
      }
    };
  }, [meetingId]);

  useEffect(() => {
    if (isRecording) {
      durationIntervalRef.current = setInterval(() => {
        setDuration((prev) => prev + 1);
      }, 1000);
    } else {
      if (durationIntervalRef.current) {
        clearInterval(durationIntervalRef.current);
      }
    }

    return () => {
      if (durationIntervalRef.current) {
        clearInterval(durationIntervalRef.current);
      }
    };
  }, [isRecording]);

  const loadMeeting = async () => {
    try {
      const data = await meetingAPI.getMeeting(meetingId);
      setMeeting(data);
      setParticipants(data.participants || []);
      setTranscripts(data.transcripts || []);
      setIsLoading(false);
    } catch (error) {
      console.error('Toplantı yüklenemedi:', error);
      alert('Toplantı bulunamadı.');
      navigate('/');
    }
  };

  const initializeWebSocket = async () => {
    try {
      websocketRef.current = new MeetingWebSocket(meetingId);

      websocketRef.current.on('connection_established', () => {
        console.log('WebSocket bağlantısı kuruldu');
        startRecording();
      });

      websocketRef.current.on('transcript', (data) => {
        setTranscripts((prev) => [...prev, data.data]);
      });

      websocketRef.current.on('processing_start', () => {
        setIsProcessing(true);
      });

      websocketRef.current.on('processing_complete', (data) => {
        setIsProcessing(false);
        console.log(`${data.segments_count} segment işlendi`);
      });

      websocketRef.current.on('error', (data) => {
        console.error('WebSocket hatası:', data.message);
        alert(`Hata: ${data.message}`);
      });

      await websocketRef.current.connect();
    } catch (error) {
      console.error('WebSocket bağlantı hatası:', error);
      alert('Bağlantı kurulamadı.');
    }
  };

  const handleStopRecording = async () => {
    stopRecording();

    if (websocketRef.current) {
      websocketRef.current.disconnect();
    }

    await meetingAPI.updateMeeting(meetingId, { status: 'completed' });

    alert('Toplantı kaydedildi!');
    navigate('/');
  };

  const handleSpeakerClick = (transcript) => {
    setSelectedTranscript(transcript);
    setIsModalOpen(true);
  };

  const handleUpdateTranscripts = async () => {
    await loadMeeting();
  };

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader className="animate-spin text-primary-600" size={48} />
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto">
      <div className="card mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-1">{meeting?.title}</h2>
            <p className="text-gray-600">
              {participants.length} Katılımcı • {transcripts.length} Transkript
            </p>
          </div>

          <div className="flex items-center gap-4">
            {isProcessing && (
              <div className="flex items-center gap-2 text-blue-600">
                <Loader className="animate-spin" size={20} />
                <span className="text-sm font-medium">İşleniyor...</span>
              </div>
            )}

            <div className="flex items-center gap-3">
              {isRecording && (
                <div className="flex items-center gap-2 text-red-600">
                  <Circle className="fill-current animate-pulse" size={12} />
                  <span className="font-mono text-xl font-bold">{formatDuration(duration)}</span>
                </div>
              )}

              <button
                onClick={handleStopRecording}
                disabled={!isRecording}
                className="bg-red-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-red-700 transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center gap-2"
              >
                <Square size={20} />
                Kaydı Durdur
              </button>
            </div>
          </div>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg mb-6">
          {error}
        </div>
      )}

      <div className="card">
        <h3 className="text-lg font-bold text-gray-900 mb-4">Canlı Transkript</h3>
        <TranscriptTable
          transcripts={transcripts}
          participants={participants}
          onSpeakerClick={handleSpeakerClick}
        />
      </div>

      <SpeakerAliasModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        transcript={selectedTranscript}
        participants={participants}
        onUpdate={handleUpdateTranscripts}
      />
    </div>
  );
}
