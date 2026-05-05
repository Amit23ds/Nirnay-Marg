import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import UploadZone from '../components/UploadZone';

const UploadPage = () => {
  const navigate = useNavigate();
  const [recentUploads, setRecentUploads] = useState([]);

  const handleUploadComplete = (caseRecordId) => {
    navigate(`/review/${caseRecordId}`);
  };

  return (
    <div className="main-content" style={{ padding: '2rem' }}>
      <div className="page-header">
        <h1>Upload Court Judgment</h1>
        <p>Upload PDF judgment files from CCMS or directly to begin processing</p>
      </div>

      <div style={{ maxWidth: '800px', margin: '0 auto', marginBottom: '3rem' }}>
        <UploadZone onUploadComplete={handleUploadComplete} />
      </div>

      {recentUploads.length > 0 && (
        <div className="card">
          <h3 style={{ marginBottom: '1.5rem' }}>Recent Uploads</h3>
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Case Number</th>
                  <th>Title</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {recentUploads.map((upload) => (
                  <tr key={upload.id}>
                    <td className="font-semibold">{upload.case_number}</td>
                    <td>{upload.case_title}</td>
                    <td>
                      <span className={`badge badge-${upload.status}`}>{upload.status}</span>
                    </td>
                    <td>
                      <button
                        className="btn btn-primary btn-small"
                        onClick={() => navigate(`/review/${upload.id}`)}
                      >
                        Review
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default UploadPage;
