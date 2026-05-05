import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Navbar from './components/Navbar';
import HomePage from './pages/HomePage';
import UploadPage from './pages/UploadPage';
import ReviewPage from './pages/ReviewPage';
import VerificationPage from './pages/VerificationPage';
import DashboardPage from './pages/DashboardPage';
import { getPendingCases } from './api/verificationApi';

function App() {
  const [pendingCount, setPendingCount] = useState(0);

  useEffect(() => {
    fetchPendingCount();
    const interval = setInterval(fetchPendingCount, 30000); // Update every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchPendingCount = async () => {
    try {
      const response = await getPendingCases();
      setPendingCount(response.data.total || 0);
    } catch (error) {
      console.error('Failed to fetch pending count:', error);
    }
  };

  return (
    <Router>
      <Navbar pendingCount={pendingCount} />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/upload" element={<UploadPage />} />
        <Route path="/review/:caseId" element={<ReviewPage />} />
        <Route path="/verify/:caseId" element={<VerificationPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="*" element={<HomePage />} />
      </Routes>
      <Toaster position="top-right" />
    </Router>
  );
}

export default App;
