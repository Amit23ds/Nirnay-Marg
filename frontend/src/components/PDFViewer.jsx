import React from 'react';

const PDFViewer = ({ pdfUrl, caseTitle }) => {
  if (!pdfUrl) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
        <p className="text-muted">PDF viewer not available</p>
      </div>
    );
  }

  return (
    <div className="card">
      <h3 style={{ marginBottom: '1rem' }}>📄 {caseTitle}</h3>
      <iframe
        src={`https://docs.google.com/gview?url=${window.location.origin}${pdfUrl}&embedded=true`}
        style={{
          width: '100%',
          height: '600px',
          border: 'none',
          borderRadius: '8px',
        }}
        title="PDF Viewer"
      />
      <a
        href={pdfUrl}
        target="_blank"
        rel="noopener noreferrer"
        className="btn btn-secondary"
        style={{ marginTop: '1rem' }}
      >
        Open PDF
      </a>
    </div>
  );
};

export default PDFViewer;
