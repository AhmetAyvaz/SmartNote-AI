import { useState, useRef, useCallback } from 'react';

export const useAudioRecorder = (websocket) => {
  const [isRecording, setIsRecording] = useState(false);
  const [error, setError] = useState(null);

  const mediaRecorderRef = useRef(null);
  const audioContextRef = useRef(null);
  const streamRef = useRef(null);

  const startRecording = useCallback(async () => {
    try {
      setError(null);

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
          sampleRate: 16000,
        },
      });

      streamRef.current = stream;

      audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)({
        sampleRate: 16000,
      });

      const source = audioContextRef.current.createMediaStreamSource(stream);
      const processor = audioContextRef.current.createScriptProcessor(4096, 1, 1);

      source.connect(processor);
      processor.connect(audioContextRef.current.destination);

      processor.onaudioprocess = (e) => {
        if (!websocket || !websocket.isConnected()) {
          return;
        }

        const inputData = e.inputBuffer.getChannelData(0);
        const float32Array = new Float32Array(inputData);

        websocket.sendAudioChunk(float32Array.buffer);
      };

      setIsRecording(true);
      console.log('Recording started');

    } catch (err) {
      console.error('Error starting recording:', err);
      setError('Mikrofon erişimi reddedildi veya bir hata oluştu.');
    }
  }, [websocket]);

  const stopRecording = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }

    if (audioContextRef.current) {
      audioContextRef.current.close();
      audioContextRef.current = null;
    }

    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current = null;
    }

    if (websocket && websocket.isConnected()) {
      websocket.forceProcess();
    }

    setIsRecording(false);
    console.log('Recording stopped');
  }, [websocket]);

  return {
    isRecording,
    error,
    startRecording,
    stopRecording,
  };
};

export default useAudioRecorder;
