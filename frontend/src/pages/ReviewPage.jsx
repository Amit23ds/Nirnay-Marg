import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getExtractedData } from '../api/extractionApi';
import ExtractionPanel from '../components/ExtractionPanel';
import PDFViewer from '../components/PDFViewer';
import toast from 'react-hot-toast';

const ReviewPage = () => {
  const { caseId } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [highlightTarget, setHighlightTarget] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, [caseId]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const response = await getExtractedData(caseId);
      setData(response.data);
    } catch (error) {
      toast.error('Failed to load extracted data');
    } finally {
      setLoading(false);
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

  return (
    <div className="main-content" style={{ padding: '2rem' }}>
      <div className="page-header">
        <h1>{data.case_record.case_number}</h1>
        <p>{data.case_record.case_title}</p>
      </div>

      <div className="alert alert-warning" style={{ marginBottom: '2rem' }}>
        ⚠️ Please review AI-extracted data before proceeding. Verify accuracy.
      </div>

      <div className="verification-panel" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
        <div>
          <ExtractionPanel
            extractedFields={data.extracted_fields}
            overallConfidence={data.case_record.overall_confidence}
            onHighlight={(target) => setHighlightTarget(target)}
          />
        </div>
        <div>
          <PDFViewer pdfUrl={data.pdf_url} caseTitle={data.case_record.case_title} highlightTarget={highlightTarget} />
        </div>
      </div>

      <div style={{ textAlign: 'center', marginTop: '2rem' }}>
        <button
          className="btn btn-primary"
          onClick={() => navigate(`/verify/${caseId}`)}
        >
          Proceed to Action Plan Review
        </button>
      </div>
    </div>
  );
};

export default ReviewPage;
