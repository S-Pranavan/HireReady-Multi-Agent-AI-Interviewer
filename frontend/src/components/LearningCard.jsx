import React from 'react';
import './LearningCard.css';

function LearningCard({ content, feedback, onContinue }) {
    if (!content) return null;

    const { topic, concept, explanation, example, code_example, resources } = content;

    return (
        <div className="learning-card">
            {feedback && (
                <div className="learning-feedback-section">
                    <div className="feedback-header">
                        <h2>Your Answer Feedback</h2>
                        <span className={`grade-badge ${feedback.grade >= 8 ? 'grade-excellent' : feedback.grade >= 5 ? 'grade-good' : 'grade-poor'}`}>
                            {feedback.grade}/10
                        </span>
                    </div>
                    <p className="feedback-text">{feedback.feedback}</p>
                    <div className="divider"></div>
                </div>
            )}

            <div className="learning-header">
                <span className="learning-icon">💡</span>
                <h3>Let's Learn: {concept || topic}</h3>
            </div>

            <div className="learning-content">
                <div className="learning-section">
                    <h4>📖 Explanation</h4>
                    <p className="explanation-text">{explanation}</p>
                </div>

                {example && (
                    <div className="learning-section">
                        <h4>🌍 Real-World Example</h4>
                        <p className="example-text">{example}</p>
                    </div>
                )}

                {code_example && (
                    <div className="learning-section">
                        <h4>💻 Code Example</h4>
                        <pre className="code-block">
                            <code>{code_example}</code>
                        </pre>
                    </div>
                )}

                {resources && resources.length > 0 && (
                    <div className="learning-section">
                        <h4>📚 Learn More</h4>
                        <ul className="resources-list">
                            {resources.map((resource, index) => (
                                <li key={index}>
                                    <a
                                        href={resource.url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="resource-link"
                                    >
                                        {resource.title}
                                    </a>
                                </li>
                            ))}
                        </ul>
                    </div>
                )}
            </div>

            <div className="learning-footer">
                <p className="encouragement-text">
                    ✨ Don't worry! Everyone learns at their own pace. Review the above and continue when ready.
                </p>
                <button
                    className="continue-button"
                    onClick={onContinue}
                >
                    I Understand, Continue →
                </button>
            </div>
        </div>
    );
}

export default LearningCard;
