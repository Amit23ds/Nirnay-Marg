import apiClient from './apiClient';

export const uploadJudgment = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  return apiClient.post('/api/upload/judgment', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
};

export const checkUploadStatus = (caseRecordId) => {
  return apiClient.get(`/api/upload/status/${caseRecordId}`);
};
