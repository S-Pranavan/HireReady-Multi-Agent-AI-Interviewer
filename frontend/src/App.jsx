import { useState } from 'react';
import './App.css';
import CVUpload from './components/CVUpload';
import Interview from './components/Interview';
import Report from './components/Report';

function App() {
  const [currentStep, setCurrentStep] = useState('upload'); // upload, interview, report
  const [sessionData, setSessionData] = useState(null);
  const [reportData, setReportData] = useState(null);

  const handleCVUploaded = (data) => {
    setSessionData(data);
    setCurrentStep('interview');
  };

  const handleInterviewComplete = (report) => {
    setReportData(report);
    setCurrentStep('report');
  };

  const handleRestart = () => {
    setCurrentStep('upload');
    setSessionData(null);
    setReportData(null);
  };

  return (
    <div className="app">
      <header>
        <div className="header-content">
          <div className="logo">🎯 HireReady</div>
          <div className="header-subtitle">AI-Powered Job Readiness Assessment</div>
        </div>
      </header>

      <main className="container">
        {currentStep === 'upload' && (
          <CVUpload onCVUploaded={handleCVUploaded} />
        )}

        {currentStep === 'interview' && sessionData && (
          <Interview
            sessionData={sessionData}
            onComplete={handleInterviewComplete}
          />
        )}

        {currentStep === 'report' && reportData && (
          <Report
            reportData={reportData}
            onRestart={handleRestart}
          />
        )}
      </main>

      <footer className="footer">
        <div className="container">
          <p>&copy; 2026 HireReady - AIOT Assignment Project</p>
        </div>
      </footer>
    </div>
  );
}

export default App;
