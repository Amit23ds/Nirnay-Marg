import React, { useCallback, useState, useEffect } from 'react';
import { useDropzone } from 'react-dropzone';
import { uploadJudgment, checkUploadStatus } from '../api/uploadApi';
import toast from 'react-hot-toast';

const UploadZone = ({ onUploadComplete }) => {
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [processing, setProcessing] = useState(false);
  const [caseRecordId, setCaseRecordId] = useState(null);
  const MAX_FILE_SIZE = 50 * 1024 * 1024;

  const onDrop = useCallback(async (acceptedFiles) => {
    if (acceptedFiles.length === 0) {
      toast.error('Only PDF files are allowed');
      return;
    }

    const file = acceptedFiles[0];

    if (file.size > MAX_FILE_SIZE) {
      toast.error('File size exceeds 50MB limit');
      return;
    }

    try {
      setUploading(true);
      setProgress(10);

      const response = await uploadJudgment(file);
      setCaseRecordId(response.data.case_record_id);
      setProgress(50);
      setUploading(false);
      setProcessing(true);

      // Poll for status
      pollStatus(response.data.case_record_id);
    } catch (error) {
      setUploading(false);
      toast.error('Upload failed: ' + error.message);
    }
  }, []);

  const pollStatus = (id) => {
    const interval = setInterval(async () => {
      try {
        const response = await checkUploadStatus(id);
        const { status, progress: statusProgress } = response.data;

        setProgress(statusProgress);

        if (status === 'extracted') {
          clearInterval(interval);
          setProcessing(false);
          toast.success('Processing complete!');
          onUploadComplete && onUploadComplete(id);
        } else if (status === 'failed') {
          clearInterval(interval);
          setProcessing(false);
          toast.error('Processing failed');
        }
      } catch (error) {
        console.error('Status check error:', error);
      }
    }, 2000);

    // Timeout after 5 minutes
    setTimeout(() => {
      clearInterval(interval);
      if (processing) {
        setProcessing(false);
        toast.error('Processing timeout');
      }
    }, 300000);
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
  });

  const stages = [
    '📄 Parsing PDF...',
    '🔍 Extracting text...',
    '🤖 AI Analysis...',
    '📋 Generating Action Plan...',
    '✅ Ready for Review',
  ];

  const currentStage = Math.floor((progress / 100) * stages.length);

  return (
    <div>
      <div
        {...getRootProps()}
        className={`upload-zone ${isDragActive ? 'drag-active' : ''}`}
      >
        <input {...getInputProps()} />
        <div className="upload-zone-icon">📄</div>
        <div className="upload-zone-text">Drop court judgment PDF here</div>
        <div className="upload-zone-subtext">or click to select file (max 50MB)</div>
      </div>

      {(uploading || processing) && (
        <div style={{ marginTop: '2rem' }}>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
          <p style={{ textAlign: 'center', marginTop: '1rem', color: 'var(--text-secondary)' }}>
            {stages[currentStage]}
          </p>
        </div>
      )}

      {caseRecordId && !processing && (
        <div className="alert alert-success" style={{ marginTop: '1rem' }}>
          Processing complete! Ready to review extracted data.
        </div>
      )}
    </div>
  );
};

export default UploadZone;
