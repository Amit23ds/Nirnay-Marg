import React, { useState } from 'react';

const EditableField = ({ value, onSave, field }) => {
  const [isEditing, setIsEditing] = useState(false);
  const [editValue, setEditValue] = useState(value);

  const handleSave = () => {
    onSave(field.id, editValue);
    setIsEditing(false);
  };

  if (isEditing) {
    return (
      <div style={{ marginBottom: '1rem' }}>
        <textarea
          value={editValue}
          onChange={(e) => setEditValue(e.target.value)}
          style={{ marginBottom: '0.5rem' }}
        />
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button className="btn btn-success btn-small" onClick={handleSave}>
            Save
          </button>
          <button
            className="btn btn-secondary btn-small"
            onClick={() => setIsEditing(false)}
          >
            Cancel
          </button>
        </div>
      </div>
    );
  }

  return (
    <div
      style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '0.5rem',
      }}
    >
      <span>{value}</span>
      <button
        className="btn btn-icon"
        onClick={() => setIsEditing(true)}
        title="Edit field"
      >
        ✏️
      </button>
    </div>
  );
};

export default EditableField;
