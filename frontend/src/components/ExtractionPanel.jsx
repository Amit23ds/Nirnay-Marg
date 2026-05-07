import React, { useState } from 'react';
import ConfidenceBadge from './ConfidenceBadge';
import EditableField from './EditableField';

const ExtractionPanel = ({ extractedFields, onFieldUpdate, overallConfidence, onHighlight }) => {
  const [expandedField, setExpandedField] = useState(null);

  if (!extractedFields || extractedFields.length === 0) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '2rem' }}>
        <p className="text-muted">No extracted fields available</p>
      </div>
    );
  }

  return (
    <div>
      {overallConfidence < 0.6 && (
        <div className="alert alert-warning">
          ⚠️ Low confidence extraction - careful review required
        </div>
      )}

      <div style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ marginBottom: '0.5rem' }}>Overall Confidence</h3>
        <ConfidenceBadge score={overallConfidence} showBar={true} />
      </div>

      <div className="grid grid-1">
        {extractedFields.map((field) => (
          <div key={field.id} className="card">
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'start',
                marginBottom: '1rem',
              }}
            >
              <h4>{field.field_name}</h4>
              <ConfidenceBadge score={field.confidence_score} showBar={false} />
            </div>

            <p
              style={{
                backgroundColor: '#f3f4f6',
                padding: '1rem',
                borderRadius: '8px',
                marginBottom: '1rem',
                fontFamily: 'monospace',
                fontSize: '0.9rem',
                color: 'var(--text-secondary)',
              }}
            >
              {field.field_value}
            </p>

            {field.source_text_snippet && (
              <details style={{ marginBottom: '1rem' }}>
                <summary style={{ cursor: 'pointer', color: 'var(--text-secondary)' }}>
                  Source Text
                </summary>
                <p
                  style={{
                    marginTop: '0.5rem',
                    paddingTop: '0.5rem',
                    borderTop: '1px solid var(--border)',
                    fontSize: '0.85rem',
                    fontStyle: 'italic',
                    color: 'var(--text-secondary)',
                  }}
                >
                  {field.source_text_snippet}
                </p>

                <div style={{ marginTop: '0.5rem', display: 'flex', gap: '0.5rem' }}>
                  <button
                    className="btn btn-outline"
                    onClick={() => onHighlight && onHighlight({ page_number: field.page_number || field.source_page, char_offset: field.char_offset })}
                  >
                    🔦 Highlight in PDF
                  </button>
                </div>
              </details>
            )}

            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <button className="btn btn-success btn-small">✓ Approve</button>
              <button className="btn btn-warning btn-small">✏️ Edit</button>
              <button className="btn btn-danger btn-small">✗ Reject</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ExtractionPanel;
