import apiClient from './apiClient';

export const getDashboardStats = () => {
  return apiClient.get('/api/dashboard/stats');
};

export const getActionPlans = (filters = {}) => {
  return apiClient.get('/api/dashboard/action-plans', { params: filters });
};

export const getDepartmentView = (departmentName) => {
  return apiClient.get(`/api/dashboard/department/${departmentName}`);
};

export const getCases = (status = null) => {
  return apiClient.get('/api/dashboard/cases', { params: { status } });
};

export const exportCase = (caseRecordId) => {
  return apiClient.get(`/api/dashboard/export/${caseRecordId}`);
};
