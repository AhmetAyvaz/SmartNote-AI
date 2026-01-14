import { Edit2, CheckCircle } from 'lucide-react';

export default function TranscriptTable({ transcripts, participants, onSpeakerClick }) {
  const getSpeakerDisplay = (transcript) => {
    if (transcript.speaker_alias_name) {
      return {
        name: transcript.speaker_alias_name,
        isAssigned: true
      };
    }

    const speakerNum = transcript.speaker_id.replace('SPEAKER_', '');
    const num = parseInt(speakerNum) + 1;
    return {
      name: `Bilinmeyen ${num}`,
      isAssigned: false
    };
  };

  if (transcripts.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        <p className="text-lg">Henüz transkript yok</p>
        <p className="text-sm mt-2">Konuşmalar gelmeye başladığında burada görünecek</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-12 gap-4 px-4 py-2 bg-gray-100 rounded-lg font-medium text-sm text-gray-600">
        <div className="col-span-2">ZAMAN</div>
        <div className="col-span-3">KONUŞMACI</div>
        <div className="col-span-7">KONUŞMA</div>
      </div>

      <div className="space-y-2">
        {transcripts.map((transcript) => {
          const speaker = getSpeakerDisplay(transcript);

          return (
            <div
              key={transcript.id}
              className="grid grid-cols-12 gap-4 px-4 py-3 bg-white rounded-lg border border-gray-200 hover:border-gray-300 transition-colors"
            >
              <div className="col-span-2 flex items-center text-gray-600 font-mono text-sm">
                {transcript.formatted_timestamp}
              </div>

              <div className="col-span-3 flex items-center gap-2">
                <button
                  onClick={() => onSpeakerClick(transcript)}
                  className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                    speaker.isAssigned
                      ? 'bg-primary-50 text-primary-700 hover:bg-primary-100'
                      : 'bg-orange-50 text-orange-700 hover:bg-orange-100'
                  }`}
                >
                  {speaker.isAssigned && (
                    <CheckCircle size={14} className="text-primary-600" />
                  )}
                  {!speaker.isAssigned && (
                    <Edit2 size={14} />
                  )}
                  {speaker.name}
                </button>
              </div>

              <div className="col-span-7 flex items-center text-gray-900">
                {transcript.content}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
