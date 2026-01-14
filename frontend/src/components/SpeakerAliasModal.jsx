import { useState } from 'react';
import { X, User, Check } from 'lucide-react';
import { transcriptAPI } from '../services/api';

export default function SpeakerAliasModal({ isOpen, onClose, transcript, participants, onUpdate }) {
  const [selectedParticipant, setSelectedParticipant] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  if (!isOpen || !transcript) return null;

  const handleAssign = async () => {
    if (!selectedParticipant) return;

    setIsLoading(true);
    try {
      await transcriptAPI.bulkUpdateSpeaker(
        transcript.speaker_id,
        selectedParticipant.id
      );

      onUpdate();
      onClose();
    } catch (error) {
      console.error('Konuşmacı eşleştirme hatası:', error);
      alert('Bir hata oluştu.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-xl max-w-md w-full mx-4">
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <h3 className="text-xl font-bold text-gray-900">Konuşmacıyı Seç</h3>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X size={24} />
          </button>
        </div>

        <div className="p-6">
          <div className="mb-4">
            <p className="text-sm text-gray-600 mb-2">BU SESİ EŞLEŞTİR:</p>
            <div className="bg-gray-50 px-4 py-2 rounded-lg">
              <p className="font-medium text-orange-600">{transcript.speaker_id}</p>
            </div>
          </div>

          <div>
            <p className="text-sm text-gray-600 mb-2">KATILIMCI SEÇİN:</p>
            <div className="space-y-2">
              {participants.map((participant) => (
                <button
                  key={participant.id}
                  onClick={() => setSelectedParticipant(participant)}
                  className={`w-full flex items-center justify-between px-4 py-3 rounded-lg border-2 transition-all ${
                    selectedParticipant?.id === participant.id
                      ? 'border-primary-500 bg-primary-50'
                      : 'border-gray-200 hover:border-gray-300 bg-white'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center">
                      <User size={16} className="text-gray-600" />
                    </div>
                    <span className="font-medium text-gray-900">{participant.name}</span>
                  </div>
                  {selectedParticipant?.id === participant.id && (
                    <Check size={20} className="text-primary-600" />
                  )}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="flex gap-3 p-6 border-t border-gray-200">
          <button
            onClick={onClose}
            className="flex-1 btn-secondary"
            disabled={isLoading}
          >
            İptal
          </button>
          <button
            onClick={handleAssign}
            disabled={!selectedParticipant || isLoading}
            className="flex-1 btn-primary disabled:bg-gray-300 disabled:cursor-not-allowed"
          >
            {isLoading ? 'Eşleştiriliyor...' : 'Eşleştir'}
          </button>
        </div>
      </div>
    </div>
  );
}
