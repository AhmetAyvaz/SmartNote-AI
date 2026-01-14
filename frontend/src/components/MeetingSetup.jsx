import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Calendar, Users, Plus, X, Play } from 'lucide-react';
import { meetingAPI, participantAPI } from '../services/api';

export default function MeetingSetup() {
  const navigate = useNavigate();
  const [title, setTitle] = useState('');
  const [date, setDate] = useState(new Date().toISOString().slice(0, 16));
  const [participants, setParticipants] = useState([]);
  const [currentParticipant, setCurrentParticipant] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const addParticipant = () => {
    if (currentParticipant.trim()) {
      setParticipants([...participants, currentParticipant.trim()]);
      setCurrentParticipant('');
    }
  };

  const removeParticipant = (index) => {
    setParticipants(participants.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const meeting = await meetingAPI.createMeeting({
        title,
        date: new Date(date).toISOString(),
        status: 'pending'
      });

      for (const participantName of participants) {
        await meetingAPI.addParticipant(meeting.id, {
          name: participantName,
          expected: true
        });
      }

      navigate(`/meeting/${meeting.id}`);
    } catch (error) {
      console.error('Toplantı oluşturma hatası:', error);
      const errorMessage = error.response?.data?.detail || error.message || 'Bilinmeyen hata';
      alert('Hata: ' + errorMessage);
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto">
      <div className="card">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
            <Calendar className="text-primary-600" size={24} />
          </div>
          <h2 className="text-2xl font-bold text-gray-900">Toplantı Detaylarını Girin</h2>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              TOPLANTI KONUSU
            </label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Haftalık Değerlendirme..."
              className="input-field"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              TARİH
            </label>
            <input
              type="datetime-local"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              className="input-field"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              KATILIMCI LİSTESİ
            </label>
            <div className="flex gap-2 mb-3">
              <input
                type="text"
                value={currentParticipant}
                onChange={(e) => setCurrentParticipant(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addParticipant())}
                placeholder="İsim ekle..."
                className="input-field flex-1"
              />
              <button
                type="button"
                onClick={addParticipant}
                className="w-12 h-12 bg-primary-600 text-white rounded-lg flex items-center justify-center hover:bg-primary-700 transition-colors"
              >
                <Plus size={20} />
              </button>
            </div>

            {participants.length > 0 && (
              <div className="space-y-2">
                {participants.map((participant, index) => (
                  <div
                    key={index}
                    className="flex items-center justify-between bg-gray-50 px-4 py-2 rounded-lg"
                  >
                    <div className="flex items-center gap-2">
                      <Users size={16} className="text-gray-400" />
                      <span className="text-gray-900">{participant}</span>
                    </div>
                    <button
                      type="button"
                      onClick={() => removeParticipant(index)}
                      className="text-gray-400 hover:text-red-500 transition-colors"
                    >
                      <X size={18} />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          <button
            type="submit"
            disabled={isLoading || !title}
            className="w-full bg-primary-600 text-white py-4 rounded-lg font-medium hover:bg-primary-700 transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {isLoading ? (
              'Oluşturuluyor...'
            ) : (
              <>
                <Play size={20} />
                Toplantıyı Başlat
              </>
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
