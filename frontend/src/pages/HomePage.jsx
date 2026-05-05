import React from 'react';
import { useNavigate } from 'react-router-dom';
import DashboardCard from '../components/DashboardCard';

const HomePage = () => {
  const navigate = useNavigate();

  const features = [
    { icon: '📄', title: 'Upload PDF', description: 'Upload court judgment PDFs from CCMS or directly' },
    { icon: '🤖', title: 'AI Extraction', description: 'AI extracts key information automatically' },
    { icon: '✅', title: 'Human Verification', description: 'Review and verify before use' },
    { icon: '📊', title: 'Dashboard', description: 'Track all action plans in one place' },
  ];

  const steps = [
    { num: 1, title: 'Upload Judgment', desc: 'Upload a court judgment PDF file' },
    { num: 2, title: 'AI Processing', desc: 'System extracts structured data using AI' },
    { num: 3, title: 'Human Review', desc: 'Verify extracted data and action plans' },
    { num: 4, title: 'Dashboard View', desc: 'Track verified action plans' },
  ];

  return (
    <div className="main-content" style={{ padding: '2rem' }}>
      <div style={{ textAlign: 'center', marginBottom: '4rem' }}>
        <h1 style={{ fontSize: '3rem', marginBottom: '1rem', color: 'var(--primary)' }}>
          ⚖️ NirnayMarg
        </h1>
        <p style={{ fontSize: '1.3rem', color: 'var(--text-secondary)', marginBottom: '2rem' }}>
          AI-Powered Court Judgment to Action Plan Converter
        </p>
        <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
          <button className="btn btn-primary" onClick={() => navigate('/upload')}>
            Get Started
          </button>
          <button className="btn btn-secondary" onClick={() => navigate('/dashboard')}>
            View Dashboard
          </button>
        </div>
      </div>

      <div style={{ marginBottom: '4rem' }}>
        <h2 style={{ textAlign: 'center', marginBottom: '2rem' }}>How It Works</h2>
        <div className="grid grid-2" style={{ maxWidth: '1000px', margin: '0 auto' }}>
          {features.map((feature, idx) => (
            <div key={idx} className="card" style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '2.5rem', marginBottom: '1rem' }}>{feature.icon}</div>
              <h3>{feature.title}</h3>
              <p className="text-muted">{feature.description}</p>
            </div>
          ))}
        </div>
      </div>

      <div style={{ marginBottom: '4rem' }}>
        <h2 style={{ textAlign: 'center', marginBottom: '2rem' }}>Process Steps</h2>
        <div style={{ maxWidth: '800px', margin: '0 auto' }}>
          {steps.map((step, idx) => (
            <div key={idx} style={{ display: 'flex', gap: '1.5rem', marginBottom: '2rem' }}>
              <div style={{
                width: '40px',
                height: '40px',
                borderRadius: '50%',
                backgroundColor: 'var(--primary)',
                color: 'white',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontWeight: 'bold',
              }}>
                {step.num}
              </div>
              <div style={{ flex: 1 }}>
                <h3>{step.title}</h3>
                <p className="text-muted">{step.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="card" style={{ backgroundColor: '#f0f9ff', borderColor: 'var(--primary)', textAlign: 'center', marginBottom: '2rem' }}>
        <h3>Government Integration</h3>
        <p className="text-muted">
          NirnayMarg is built for Government of India departments to efficiently manage court judgment compliance
          and action plans through the CCMS system.
        </p>
      </div>
    </div>
  );
};

export default HomePage;
