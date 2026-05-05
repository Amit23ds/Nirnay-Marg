import React, { useState } from 'react';
import ExtractionPanel from './ExtractionPanel';
import ActionPlanCard from './ActionPlanCard';

const VerificationWorkflow = ({ caseRecord, extractedFields, actionPlans, onSubmit }) => {
  const [activeTab, setActiveTab] = useState('extracted');
  const [decisions, setDecisions] = useState({});
  const [approved, setApproved] = useState(0);
  const [edited, setEdited] = useState(0);
  const [rejected, setRejected] = useState(0);

  const handleApprove = (itemId) => {
    setDecisions({ ...decisions, [itemId]: 'approved' });
    setApproved(approved + 1);
  };

  const handleReject = (itemId) => {
    setDecisions({ ...decisions, [itemId]: 'rejected' });
    setRejected(rejected + 1);
  };

  const handleEdit = (itemId, editedData) => {
    setDecisions({ ...decisions, [itemId]: { decision: 'edited', data: editedData } });
    setEdited(edited + 1);
  };

  const handleSubmit = () => {
    const fieldDecisions = Object.entries(decisions).map(([id, decision]) => ({
      field_id: id,
      decision: typeof decision === 'string' ? decision : decision.decision,
      edited_value: typeof decision === 'object' ? decision.data : null,
    }));

    const verificationData = {
      reviewer_name: 'Reviewer',
      reviewer_department: 'Legal Department',
      field_decisions: fieldDecisions,
      action_plan_decisions: [],
    };

    onSubmit(verificationData);
  };

  return (
    <div>
      <div style={{ marginBottom: '2rem' }}>
        <h2>{caseRecord.case_number}: {caseRecord.case_title}</h2>
        <p className="text-muted">{caseRecord.court_name} | {caseRecord.date_of_order}</p>
      </div>

      <div style={{ marginBottom: '2rem', display: 'flex', gap: '1rem', borderBottom: '1px solid var(--border)' }}>
        <button
          className={activeTab === 'extracted' ? 'btn btn-primary' : 'btn btn-secondary'}
          onClick={() => setActiveTab('extracted')}
        >
          Extracted Data
        </button>
        <button
          className={activeTab === 'actions' ? 'btn btn-primary' : 'btn btn-secondary'}
          onClick={() => setActiveTab('actions')}
        >
          Action Plans
        </button>
        <button
          className={activeTab === 'summary' ? 'btn btn-primary' : 'btn btn-secondary'}
          onClick={() => setActiveTab('summary')}
        >
          Summary
        </button>
      </div>

      <div style={{ minHeight: '400px', marginBottom: '2rem' }}>
        {activeTab === 'extracted' && (
          <ExtractionPanel
            extractedFields={extractedFields}
            overallConfidence={caseRecord.overall_confidence}
          />
        )}

        {activeTab === 'actions' && (
          <div>
            {actionPlans && actionPlans.length > 0 ? (
              actionPlans.map((plan) => (
                <ActionPlanCard
                  key={plan.id}
                  plan={plan}
                  onApprove={handleApprove}
                  onEdit={handleEdit}
                  onReject={handleReject}
                />
              ))
            ) : (
              <div className="card" style={{ textAlign: 'center', padding: '2rem' }}>
                <p className="text-muted">No action plans available</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'summary' && (
          <div className="card">
            <h3 style={{ marginBottom: '1.5rem' }}>Verification Summary</h3>
            <div className="grid grid-4" style={{ marginBottom: '2rem' }}>
              <div>
                <p className="text-muted text-sm">Total Items</p>
                <p className="font-bold text-lg">{(approved + edited + rejected)}</p>
              </div>
              <div>
                <p className="text-muted text-sm">Approved</p>
                <p className="font-bold text-lg" style={{ color: 'var(--success)' }}>{approved}</p>
              </div>
              <div>
                <p className="text-muted text-sm">Edited</p>
                <p className="font-bold text-lg" style={{ color: 'var(--warning)' }}>{edited}</p>
              </div>
              <div>
                <p className="text-muted text-sm">Rejected</p>
                <p className="font-bold text-lg" style={{ color: 'var(--danger)' }}>{rejected}</p>
              </div>
            </div>

            <div className="form-group">
              <label>Overall Comments</label>
              <textarea placeholder="Enter any additional comments about this verification" />
            </div>
          </div>
        )}
      </div>

      <div className="action-bar">
        <button className="btn btn-danger">Reject All</button>
        <button className="btn btn-success">Approve All</button>
        <button className="btn btn-primary" onClick={handleSubmit}>
          Submit Verification
        </button>
      </div>
    </div>
  );
};

export default VerificationWorkflow;
