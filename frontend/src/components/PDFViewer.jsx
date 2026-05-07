import React, { useRef, useEffect, useState } from 'react';
import { Document, Page, pdfjs } from 'react-pdf';

pdfjs.GlobalWorkerOptions.workerSrc = `//cdnjs.cloudflare.com/ajax/libs/pdf.js/${pdfjs.version}/pdf.worker.min.js`;

const PDFViewer = ({ pdfUrl, caseTitle, highlightTarget }) => {
  const containerRef = useRef(null);
  const [numPages, setNumPages] = useState(null);

  useEffect(() => {
    if (highlightTarget && highlightTarget.page_number) {
      const el = document.getElementById(`pdf-page-${highlightTarget.page_number}`);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        // add visual highlight
        el.classList.add('pdf-highlight');
        setTimeout(() => el.classList.remove('pdf-highlight'), 3000);
      }
    }
  }, [highlightTarget]);

  if (!pdfUrl) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
        <p className="text-muted">PDF viewer not available</p>
      </div>
    );
  }

  return (
    <div className="card" ref={containerRef} style={{ padding: '1rem' }}>
      <h3 style={{ marginBottom: '1rem' }}>📄 {caseTitle}</h3>
      <div style={{ height: '600px', overflow: 'auto' }}>
        <Document
          file={pdfUrl}
          onLoadSuccess={({ numPages }) => setNumPages(numPages)}
          loading={<div>Loading PDF...</div>}
        >
          {Array.from(new Array(numPages), (el, index) => (
            <div id={`pdf-page-${index + 1}`} key={`page_${index + 1}`} style={{ marginBottom: '1rem' }}>
              <Page pageNumber={index + 1} width={700} />
            </div>
          ))}
        </Document>
      </div>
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
