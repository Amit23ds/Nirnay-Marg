import React, { useState } from 'react';
import clsx from 'clsx';
import ConfidenceBadge from './ConfidenceBadge';

const ActionPlanCard = ({ plan, onApprove, onEdit, onReject }) => {
  const [isEditing, setIsEditing] = useState(false);
  const [editedPlan, setEditedPlan] = useState(plan);

  const today = new Date();
  const deadline = plan.deadline_date ? new Date(plan.deadline_date) : null;
  const daysRemaining = deadline ? Math.ceil((deadline - today) / (1000 * 60 * 60 * 24)) : null;

  const isOverdue = daysRemaining !== null && daysRemaining < 0;
  const isUrgent = daysRemaining !== null && daysRemaining < 7 && daysRemaining >= 0;

  return (
    <div className="card" style={{ marginBottom: '1.5rem' }}>
      <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
        <span className={clsx('badge', `badge-${plan.priority.toLowerCase()}`)}>{plan.priority.toUpperCase()}</span>
        <span className="badge badge-pending">{plan.action_type}</span>
      </div>

      {!isEditing ? (
        <>
          <h3 style={{ marginBottom: '0.5rem' }}>{plan.action_description.substring(0, 50)}...</h3>

          <div className="grid grid-2" style={{ marginBottom: '1rem' }}>
            <div>
              <label>Responsible Department</label>
              <p className="font-semibold">{plan.responsible_department}</p>
            </div>
            <div>
              <label>Deadline</label>
              <p className={clsx('font-semibold', isOverdue && 'text-danger', isUrgent && 'text-warning')}>
                {deadline ? deadline.toLocaleDateString('en-IN') : 'Not specified'}
              </p>
              {daysRemaining !== null && (
                <p className="text-sm text-muted">
                  {isOverdue ? `⚠️ OVERDUE by ${Math.abs(daysRemaining)} days` : `${daysRemaining} days remaining`}
                </p>
              )}
            </div>
          </div>

          {plan.specific_steps && (
            <div style={{ marginBottom: '1rem' }}>
              <label>Specific Steps</label>
              <pre style={{ fontSize: '0.85rem', backgroundColor: '#f3f4f6', padding: '1rem', borderRadius: '8px', whiteSpace: 'pre-wrap' }}>
                {plan.specific_steps}
              </pre>
            </div>
          )}

          <div style={{ marginBottom: '1rem' }}>
            <ConfidenceBadge score={plan.ai_confidence} showBar={true} />
          </div>

          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            <button className="btn btn-success btn-small" onClick={() => onApprove(plan.id)}>
              ✓ Approve
            </button>
            <button className="btn btn-warning btn-small" onClick={() => setIsEditing(true)}>
              ✏️ Edit
            </button>
            <button className="btn btn-danger btn-small" onClick={() => onReject(plan.id)}>
              ✗ Reject
            </button>
          </div>
        </>
      ) : (
        <div>
          <div className="form-group">
            <label>Action Description</label>
            <textarea
              value={editedPlan.action_description}
              onChange={(e) => setEditedPlan({ ...editedPlan, action_description: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label>Responsible Department</label>
            <input
              type="text"
              value={editedPlan.responsible_department}
              onChange={(e) => setEditedPlan({ ...editedPlan, responsible_department: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label>Priority</label>
            <select
              value={editedPlan.priority}
              onChange={(e) => setEditedPlan({ ...editedPlan, priority: e.target.value })}
            >
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
          </div>
          <div className="form-group">
            <label>Reviewer Notes</label>
            <textarea
              placeholder="Enter your notes about this plan"
              defaultValue={plan.reviewer_notes || ''}
            />
          </div>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <button
              className="btn btn-success btn-small"
              onClick={() => {
                onEdit(plan.id, editedPlan);
                setIsEditing(false);
              }}
            >
              Save Changes
            </button>
            <button className="btn btn-secondary btn-small" onClick={() => setIsEditing(false)}>
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default ActionPlanCard;
