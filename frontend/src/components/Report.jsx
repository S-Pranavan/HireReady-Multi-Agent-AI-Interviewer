import './Report.css';

function Report({ reportData, onRestart }) {
    const getStatusIcon = () => {
        return reportData.is_ready ? '✅' : '📊';
    };

    const getStatusText = () => {
        return reportData.is_ready ? 'Ready for the Role!' : 'Needs Improvement';
    };

    const getScoreColor = (score) => {
        if (score >= 4) return 'score-excellent';
        if (score >= 3) return 'score-good';
        if (score >= 2) return 'score-ok';
        return 'score-poor';
    };

    const getPriorityClass = (priority) => {
        switch (priority.toLowerCase()) {
            case 'high': return 'priority-high';
            case 'medium': return 'priority-medium';
            default: return 'priority-low';
        }
    };

    return (
        <div className="report-container fade-in">
            <div className="report-header">
                <div className="status-icon">{getStatusIcon()}</div>
                <h1>Job Readiness Report</h1>
                <p className="status-text">{getStatusText()}</p>
            </div>

            <div className="report-grid">
                {/* Overall Score Card */}
                <div className="card score-card">
                    <div className="card-header">
                        <h2>Overall Score</h2>
                    </div>
                    <div className={`score-display ${getScoreColor(reportData.overall_score)}`}>
                        {reportData.overall_score.toFixed(2)}<span className="score-max">/10.0</span>
                    </div>
                    <div className="score-breakdown">
                        <div className="breakdown-item">
                            <span>Questions Attempted</span>
                            <strong>{reportData.total_questions}</strong>
                        </div>
                        <div className="breakdown-item">
                            <span>Average Score</span>
                            <strong>{reportData.overall_score.toFixed(2)}</strong>
                        </div>
                        <div className="breakdown-item">
                            <span>Role</span>
                            <strong>{reportData.target_role.replace(/_/g, ' ')}</strong>
                        </div>
                    </div>
                </div>

                {/* Scores Distribution */}
                <div className="card">
                    <h3>Score Distribution</h3>
                    <div className="scores-list">
                        {reportData.scores.map((score, idx) => (
                            <div key={idx} className="score-item">
                                <span className="score-label">Q{idx + 1}</span>
                                <div className="score-bar">
                                    <div
                                        className={`score-fill ${getScoreColor(score)}`}
                                        style={{ width: `${(score / 10) * 100}%` }}
                                    ></div>
                                </div>
                                <span className="score-value">{score}/10</span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>

            {/* Strengths & Weaknesses */}
            <div className="insights-grid">
                <div className="card strengths-card">
                    <h3>💪 Strengths</h3>
                    {reportData.strengths.length > 0 ? (
                        <ul className="insights-list">
                            {reportData.strengths.map((strength, idx) => (
                                <li key={idx} className="insight-item strength">
                                    <span className="check-icon">✓</span>
                                    {strength}
                                </li>
                            ))}
                        </ul>
                    ) : (
                        <p className="empty-message">Keep practicing to build your strengths!</p>
                    )}
                </div>

                <div className="card weaknesses-card">
                    <h3>🎯 Areas for Improvement</h3>
                    {reportData.weaknesses.length > 0 ? (
                        <ul className="insights-list">
                            {reportData.weaknesses.map((weakness, idx) => (
                                <li key={idx} className="insight-item weakness">
                                    <span className="target-icon">→</span>
                                    {weakness}
                                </li>
                            ))}
                        </ul>
                    ) : (
                        <p className="empty-message">Great job! No major weaknesses identified.</p>
                    )}
                </div>
            </div>

            {/* Gap Analysis */}
            {reportData.gap_analysis && reportData.gap_analysis.length > 0 && (
                <div className="card gap-analysis-card">
                    <h3>📊 Gap Analysis</h3>
                    <p className="card-subtitle">Comparison of your performance vs. expected level</p>
                    <div className="gaps-list">
                        {reportData.gap_analysis.map((gap, idx) => (
                            <div key={idx} className="gap-item">
                                <div className="gap-header">
                                    <h4>{gap.skill}</h4>
                                    <span className={`priority-badge ${getPriorityClass(gap.priority)}`}>
                                        {gap.priority.toUpperCase()} PRIORITY
                                    </span>
                                </div>
                                <div className="gap-comparison">
                                    <div className="comparison-item">
                                        <span className="label">Your Score</span>
                                        <span className={`value ${getScoreColor(gap.current_score)}`}>
                                            {gap.current_score.toFixed(1)}/10.0
                                        </span>
                                    </div>
                                    <div className="comparison-arrow">→</div>
                                    <div className="comparison-item">
                                        <span className="label">Expected</span>
                                        <span className="value">{gap.expected_score.toFixed(1)}/10.0</span>
                                    </div>
                                    <div className="comparison-item">
                                        <span className="label">Gap</span>
                                        <span className="value gap-value">{gap.gap.toFixed(1)}</span>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Learning Recommendations */}
            {reportData.learning_recommendations && reportData.learning_recommendations.length > 0 && (
                <div className="card recommendations-card">
                    <h3>📚 Recommended Learning Path</h3>
                    <p className="card-subtitle">Curated resources to help you improve</p>
                    <div className="recommendations-list">
                        {reportData.learning_recommendations.map((rec, idx) => (
                            <div key={idx} className="recommendation-item">
                                <div className="rec-number">{idx + 1}</div>
                                <div className="rec-content">
                                    <h4>{rec.title}</h4>
                                    {rec.topic && <span className="rec-topic">{rec.topic}</span>}
                                    {rec.description && <p className="rec-description">{rec.description}</p>}
                                    {rec.url && (
                                        <a
                                            href={rec.url}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="rec-link"
                                        >
                                            View Resource →
                                        </a>
                                    )}
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Actions */}
            <div className="report-actions">
                <button onClick={onRestart} className="btn btn-primary btn-large">
                    Take Another Assessment
                </button>
            </div>
        </div>
    );
}

export default Report;
