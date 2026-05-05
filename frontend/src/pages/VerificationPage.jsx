import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getVerificationPackage, submitVerification } from '../api/verificationApi';
import VerificationWorkflow from '../components/VerificationWorkflow';
import toast from 'react-hot-toast';

const VerificationPage = () => {
  const { caseId } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [formData, setFormData] = useState({ reviewer_name: '', reviewer_department: '' });
  const [formSubmitted, setFormSubmitted] = useState(false);

  useEffect(() => {
    fetchData();
  }, [caseId]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const response = await getVerificationPackage(caseId);
      setData(response.data);
    } catch (error) {
      toast.error('Failed to load verification data');
    } finally {
      setLoading(false);
    }
  };

  const handleFormSubmit = (e) => {
    e.preventDefault();
    if (!formData.reviewer_name || !formData.reviewer_department) {
      toast.error('Please fill in all required fields');
      return;
    }
    setFormSubmitted(true);
  };

  const handleVerificationSubmit = async (verificationData) => {
    try {
      const payload = {
        ...verificationData,
        reviewer_name: formData.reviewer_name,
        reviewer_department: formData.reviewer_department,
      };
      const response = await submitVerification(caseId, payload);
      toast.success('Verification submitted successfully!');
      navigate('/dashboard');
    } catch (error) {
      toast.error('Failed to submit verification');
    }
  };

  if (loading) {
    return (
      <div className="main-content" style={{ padding: '2rem' }}>
        <p>Loading...</p>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="main-content" style={{ padding: '2rem' }}>
        <div className="card" style={{ textAlign: 'center' }}>
          <p className="text-muted">No data available</p>
        </div>
      </div>
    );
  }

  if (!formSubmitted) {
    return (
      <div className="main-content" style={{ padding: '2rem' }}>
        <div className="page-header">
          <h1>Verification</h1>
          <p>Enter reviewer details to begin verification</p>
        </div>

        <div className="card" style={{ maxWidth: '500px', margin: '0 auto' }}>
          <form onSubmit={handleFormSubmit}>
            <div className="form-group">
              <label>Reviewer Name *</label>
              <input
                type="text"
                value={formData.reviewer_name}
                onChange={(e) => setFormData({ ...formData, reviewer_name: e.target.value })}
                placeholder="Enter your name"
                required
              />
            </div>
            <div className="form-group">
              <label>Department *</label>
              <select
                value={formData.reviewer_department}
                onChange={(e) => setFormData({ ...formData, reviewer_department: e.target.value })}
                required
              >
                <option value="">Select Department</option>
                <option value="Legal Department">Legal Department</option>
                <option value="Compliance Department">Compliance Department</option>
                <option value="Finance Department">Finance Department</option>
                <option value="Administrative Department">Administrative Department</option>
              </select>
            </div>
            <button type="submit" className="btn btn-primary" style={{ width: '100%' }}>
              Start Verification
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="main-content" style={{ padding: '2rem' }}>
      <VerificationWorkflow
        caseRecord={data.case_record}
        extractedFields={data.extracted_fields}
        actionPlans={data.action_plans}
        onSubmit={handleVerificationSubmit}
      />
    </div>
  );
};

export default VerificationPage;
