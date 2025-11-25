import React, { useState, useEffect } from 'react';
import './App.css';
import Login from './components/Login';
import EvaluationsList from './components/EvaluationsList';
import EvaluationViewer from './components/EvaluationViewer';
import SystemConfigModal from './components/SystemConfigModal';
import api from './api';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedReport, setSelectedReport] = useState(null);
  const [selectedSession, setSelectedSession] = useState(null);
  const [reports, setReports] = useState([]);
  const [evaluationSummary, setEvaluationSummary] = useState(null);
  const [showConfigModal, setShowConfigModal] = useState(false);

  // Check if user is already logged in
  useEffect(() => {
    checkAuth();
  }, []);

  // Load reports when user logs in
  useEffect(() => {
    if (user) {
      loadData();
    }
  }, [user]);

  const checkAuth = async () => {
    try {
      const response = await api.get('/auth/me');
      setUser(response.data);
    } catch (error) {
      // Not logged in
    } finally {
      setLoading(false);
    }
  };

  const loadData = async () => {
    try {
      const [reportsRes, summaryRes] = await Promise.all([
        api.get('/reports'),
        api.get('/evaluation/summary')
      ]);
      setReports(reportsRes.data);
      setEvaluationSummary(summaryRes.data);
    } catch (error) {
      console.error('Failed to load data:', error);
    }
  };

  const handleLogin = async (username, password) => {
    try {
      const response = await api.post('/auth/login', { username, password });
      setUser(response.data.user);
      return { success: true };
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || 'Login failed'
      };
    }
  };

  const handleLogout = async () => {
    try {
      await api.post('/auth/logout');
      setUser(null);
      setSelectedReport(null);
      setSelectedSession(null);
      setReports([]);
      setEvaluationSummary(null);
    } catch (error) {
      console.error('Logout failed:', error);
    }
  };

  const handleSelectDocument = (sessionId, docName) => {
    setSelectedSession(sessionId);
    setSelectedReport(docName);
  };

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="spinner"></div>
        <p>Loading...</p>
      </div>
    );
  }

  if (!user) {
    return <Login onLogin={handleLogin} />;
  }

  return (
    <div className="app">
      {/* Header / Navbar */}
      <div className="navbar">
        <div className="navbar-left">
          <h1>🔍 Bias Detection Evaluation</h1>
        </div>
        <div className="navbar-right">
          <button onClick={() => setShowConfigModal(true)} className="btn-config">
            ⚙️ System Configuration
          </button>
          <span className="user-info">
            👤 {user.name} ({user.role})
          </span>
          <button onClick={handleLogout} className="btn-logout">
            Logout
          </button>
        </div>
      </div>

      {/* Main Content: Evernote-style layout */}
      <div className="main-container">
        {/* Left Sidebar: Reports List */}
        <EvaluationsList
          selectedReport={selectedReport}
          selectedSession={selectedSession}
          onSelectDocument={handleSelectDocument}
        />

        {/* Right Panel: Evaluation Viewer */}
        <EvaluationViewer
          sessionId={selectedSession}
          reportName={selectedReport}
          user={user}
        />
      </div>

      {/* System Configuration Modal */}
      <SystemConfigModal
        isOpen={showConfigModal}
        onClose={() => setShowConfigModal(false)}
      />
    </div>
  );
}

export default App;
