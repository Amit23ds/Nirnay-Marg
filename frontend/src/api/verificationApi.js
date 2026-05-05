import apiClient from './apiClient';

export const getPendingCases = () => {
  return apiClient.get('/api/verification/pending');
};

export const getVerificationPackage = (caseRecordId) => {
  return apiClient.get(`/api/verification/${caseRecordId}`);
};

export const submitVerification = (caseRecordId, verificationData) => {
  return apiClient.post(`/api/verification/${caseRecordId}/submit`, verificationData);
};

export const verifyActionPlan = (caseRecordId, planId, decisionData) => {
  return apiClient.post(
    `/api/verification/${caseRecordId}/action-plan/${planId}`,
    decisionData
  );
};
