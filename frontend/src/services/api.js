import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const meetingAPI = {
  createMeeting: async (data) => {
    const response = await api.post('/meetings/', data);
    return response.data;
  },

  getMeeting: async (id) => {
    const response = await api.get(`/meetings/${id}/`);
    return response.data;
  },

  listMeetings: async (params = {}) => {
    const response = await api.get('/meetings/', { params });
    return response.data;
  },

  updateMeeting: async (id, data) => {
    const response = await api.patch(`/meetings/${id}/`, data);
    return response.data;
  },

  addParticipant: async (meetingId, participantData) => {
    const response = await api.post(`/meetings/${meetingId}/add_participant/`, participantData);
    return response.data;
  },

  getTranscripts: async (meetingId) => {
    const response = await api.get(`/meetings/${meetingId}/transcripts/`);
    return response.data;
  },
};

export const participantAPI = {
  listParticipants: async (params = {}) => {
    const response = await api.get('/participants/', { params });
    return response.data;
  },

  createParticipant: async (data) => {
    const response = await api.post('/participants/', data);
    return response.data;
  },

  updateParticipant: async (id, data) => {
    const response = await api.patch(`/participants/${id}/`, data);
    return response.data;
  },

  deleteParticipant: async (id) => {
    await api.delete(`/participants/${id}/`);
  },
};

export const transcriptAPI = {
  listTranscripts: async (params = {}) => {
    const response = await api.get('/transcripts/', { params });
    return response.data;
  },

  getTranscript: async (id) => {
    const response = await api.get(`/transcripts/${id}/`);
    return response.data;
  },

  updateTranscript: async (id, data) => {
    const response = await api.patch(`/transcripts/${id}/`, data);
    return response.data;
  },

  editContent: async (id, content) => {
    const response = await api.patch(`/transcripts/${id}/edit_content/`, { content });
    return response.data;
  },

  bulkUpdateSpeaker: async (speakerId, participantId) => {
    const response = await api.post('/transcripts/bulk_update_speaker/', {
      speaker_id: speakerId,
      participant_id: participantId,
    });
    return response.data;
  },
};

export default api;
