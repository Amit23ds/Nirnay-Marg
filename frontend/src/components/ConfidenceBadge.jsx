import React from 'react';
import clsx from 'clsx';

const ConfidenceBadge = ({ score, showBar = true }) => {
  const percentage = Math.round(score * 100);
  
  let label = 'LOW';
  let colorClass = 'confidence-low';
  
  if (score > 0.85) {
    label = 'HIGH';
    colorClass = 'confidence-high';
  } else if (score >= 0.6) {
    label = 'MEDIUM';
    colorClass = 'confidence-medium';
  }

  return (
    <div>
      <span className={clsx('badge', colorClass)}>
        {label} CONFIDENCE ({percentage}%)
      </span>
      {showBar && (
        <div className="progress-bar" style={{ marginTop: '0.5rem' }}>
          <div
            className="progress-fill"
            style={{ width: `${percentage}%` }}
          />
        </div>
      )}
    </div>
  );
};

export default ConfidenceBadge;
