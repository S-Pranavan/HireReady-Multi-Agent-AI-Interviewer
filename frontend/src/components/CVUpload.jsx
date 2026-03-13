import { useState } from 'react';
import { api, JOB_ROLES, EXPERIENCE_LEVELS } from '../api';
import './CVUpload.css';

function CVUpload({ onCVUploaded }) {
    const [cvText, setCvText] = useState('');
    const [cvFile, setCvFile] = useState(null);
    const [noCv, setNoCv] = useState(false);
    const [activeTab, setActiveTab] = useState('text'); // text, file

    const [targetRole, setTargetRole] = useState('software_engineer');
    const [experienceLevel, setExperienceLevel] = useState('junior');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!noCv && !cvText.trim() && !cvFile) {
            setError('Please provide your CV (text or file) or select "I don\'t have a CV"');
            return;
        }

        setLoading(true);
        setError(null);

        try {
            const response = await api.uploadCV({
                cvText,
                cvFile,
                targetRole,
                experienceLevel,
                noCv
            });

            // Start interview automatically
            const interviewResponse = await api.startInterview(
                response.session_token,
                targetRole,
                experienceLevel
            );

            onCVUploaded({
                ...response,
                firstQuestion: interviewResponse.question,
                sessionToken: response.session_token
            });
        } catch (err) {
            setError(err.message || 'Failed to upload CV. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const handleSampleCV = () => {
        const sample = `John Doe
Software Engineer with 3 years of experience

SKILLS:
- Python, JavaScript, React, Node.js
- FastAPI, Django, Express
- PostgreSQL, MongoDB, Redis
- Docker, Kubernetes, AWS
- REST APIs, Microservices

EXPERIENCE:
Senior Developer at Tech Corp (2022-Present)
- Built scalable microservices handling 1M+ requests/day
- Reduced API latency by 40% through caching optimization
- Led team of 4 developers on payment integration project

Junior Developer at StartupXYZ (2020-2022)
- Developed REST APIs using Python and FastAPI
- Implemented CI/CD pipelines with GitHub Actions
- Worked with PostgreSQL and optimized database queries

EDUCATION:
B.Sc in Computer Science - University (2016-2020)

PROJECTS:
- E-commerce Platform: Built full-stack app with React and Node.js
- Data Analytics Dashboard: Created real-time analytics using Python`;

        setCvText(sample);
    };

    return (
        <div className="cv-upload-container fade-in">
            <div className="cv-upload-header">
                <h1>Welcome to HireReady 🚀</h1>
                <p className="subtitle">
                    Upload your CV and let our AI assess your job readiness with a personalized technical interview
                </p>
            </div>

            <div className="card cv-upload-card">
                <form onSubmit={handleSubmit}>
                    <div className="form-section">
                        <label className="label">
                            Target Role *
                        </label>
                        <select
                            className="select"
                            value={targetRole}
                            onChange={(e) => setTargetRole(e.target.value)}
                        >
                            {JOB_ROLES.map(role => (
                                <option key={role.value} value={role.value}>
                                    {role.label}
                                </option>
                            ))}
                        </select>
                    </div>

                    <div className="form-section">
                        <label className="label">
                            Experience Level *
                        </label>
                        <select
                            className="select"
                            value={experienceLevel}
                            onChange={(e) => setExperienceLevel(e.target.value)}
                        >
                            {EXPERIENCE_LEVELS.map(level => (
                                <option key={level.value} value={level.value}>
                                    {level.label}
                                </option>
                            ))}
                        </select>
                    </div>

                    <div className="form-section">
                        <div className="label-with-action">
                            <label className="label">
                                Your CV *
                            </label>
                            {!noCv && !cvFile && (
                                <button
                                    type="button"
                                    className="btn-link"
                                    onClick={handleSampleCV}
                                >
                                    Use Sample CV
                                </button>
                            )}
                        </div>

                        <div className="input-group">
                            <label className="checkbox-label">
                                <input
                                    type="checkbox"
                                    checked={noCv}
                                    onChange={(e) => {
                                        setNoCv(e.target.checked);
                                        if (e.target.checked) {
                                            setCvText('');
                                            setCvFile(null);
                                        }
                                    }}
                                />
                                I don't have a CV right now
                            </label>
                        </div>

                        {!noCv && (
                            <div className="tabs">
                                <button
                                    type="button"
                                    className={`tab ${activeTab === 'text' ? 'active' : ''}`}
                                    onClick={() => setActiveTab('text')}
                                >
                                    Text Input
                                </button>
                                <button
                                    type="button"
                                    className={`tab ${activeTab === 'file' ? 'active' : ''}`}
                                    onClick={() => setActiveTab('file')}
                                >
                                    File Upload
                                </button>
                            </div>
                        )}

                        {!noCv && activeTab === 'text' && (
                            <div className="tab-content">
                                <textarea
                                    className="textarea"
                                    value={cvText}
                                    onChange={(e) => setCvText(e.target.value)}
                                    placeholder="Paste your CV text here..."
                                    rows={10}
                                />
                            </div>
                        )}

                        {!noCv && activeTab === 'file' && (
                            <div className="tab-content file-upload-area">
                                <input
                                    type="file"
                                    accept=".pdf,.docx,.jpg,.jpeg,.png"
                                    onChange={(e) => setCvFile(e.target.files[0])}
                                    className="file-input"
                                />
                                <p className="help-text">
                                    Supported formats: PDF, DOCX, JPG, PNG
                                </p>
                            </div>
                        )}

                        <p className="help-text">
                            ℹ️ Your personal information (email, phone, ID numbers) will be automatically redacted for security
                        </p>
                    </div>

                    {error && (
                        <div className="alert alert-warning">
                            ⚠️ {error}
                        </div>
                    )}

                    <button
                        type="submit"
                        className="btn btn-primary btn-large"
                        disabled={loading}
                    >
                        {loading ? (
                            <>
                                <span className="loading"></span>
                                Preparing Interview...
                            </>
                        ) : (
                            <>
                                Start Assessment →
                            </>
                        )}
                    </button>
                </form>
            </div>

            <div className="features-grid">
                <div className="feature-card">
                    <div className="feature-icon">🤖</div>
                    <h3>AI-Powered</h3>
                    <p>Dynamic questions powered by Google Gemini</p>
                </div>
                <div className="feature-card">
                    <div className="feature-icon">📊</div>
                    <h3>Real-time Grading</h3>
                    <p>Intelligent 0-5 scoring with detailed feedback</p>
                </div>
                <div className="feature-card">
                    <div className="feature-icon">🎯</div>
                    <h3>Gap Analysis</h3>
                    <p>Identify skill gaps with learning recommendations</p>
                </div>
                <div className="feature-card">
                    <div className="feature-icon">🔒</div>
                    <h3>Privacy First</h3>
                    <p>Automatic PII redaction for your security</p>
                </div>
            </div>
        </div>
    );
}

export default CVUpload;
