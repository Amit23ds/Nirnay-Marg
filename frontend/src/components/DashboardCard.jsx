import React from 'react';
import clsx from 'clsx';

const DashboardCard = ({ title, value, subtitle, icon, color = 'primary', trend, onClick }) => {
  return (
    <div
      className="card"
      onClick={onClick}
      style={{ cursor: onClick ? 'pointer' : 'default' }}
    >
      <div className="flex-between">
        <div>
          <h3 className="text-muted text-sm mb-1">{title}</h3>
          <div className="text-lg font-bold mb-1">{value}</div>
          {subtitle && <p className="text-sm text-muted">{subtitle}</p>}
        </div>
        {icon && (
          <div
            style={{
              width: '60px',
              height: '60px',
              borderRadius: '12px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '2rem',
              backgroundColor: `rgba(26, 58, 92, 0.1)`,
              color: 'var(--primary)',
            }}
          >
            {icon}
          </div>
        )}
      </div>
      {trend && (
        <div style={{ marginTop: '1rem', fontSize: '0.875rem' }}>
          <span style={{ color: trend > 0 ? 'var(--success)' : 'var(--danger)' }}>
            {trend > 0 ? '↑' : '↓'} {Math.abs(trend)}%
          </span>
        </div>
      )}
    </div>
  );
};

export default DashboardCard;
