import apiClient from './apiClient';

export const getExtractedData = (caseRecordId) => {
  return apiClient.get(`/api/extraction/${caseRecordId}`);
};

export const getPDFHighlights = (caseRecordId) => {
  return apiClient.get(`/api/extraction/${caseRecordId}/pdf-highlight`);
};

export const updateExtractedField = (caseRecordId, fieldId, fieldUpdate) => {
  return apiClient.put(`/api/extraction/${caseRecordId}/field/${fieldId}`, fieldUpdate);
};
