import { useState, useEffect, useRef } from 'react';
import { api } from '../api';
import LearningCard from './LearningCard';
import './Interview.css';

function Interview({ sessionData, onComplete }) {
    const [currentQuestion, setCurrentQuestion] = useState(sessionData.firstQuestion);
    const [answer, setAnswer] = useState('');
    const [pendingQuestion, setPendingQuestion] = useState(null);
    const [loading, setLoading] = useState(false);
    const [feedback, setFeedback] = useState(null);
    const [questionHistory, setQuestionHistory] = useState([]);
    // Learning Mode State
    const [learningContent, setLearningContent] = useState(null);
    const [showLearning, setShowLearning] = useState(false);
    // Voice State
    const [isListening, setIsListening] = useState(false);
    const [ttsEnabled, setTtsEnabled] = useState(true);

    // Speech Recognition Ref
    const recognitionRef = useRef(null);

    // Speak question when it changes
    useEffect(() => {
        if (ttsEnabled && currentQuestion?.question_text && 'speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance(currentQuestion.question_text);
            window.speechSynthesis.speak(utterance);
        }
    }, [currentQuestion, ttsEnabled]);

    // Initialize Speech Recognition
    useEffect(() => {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

        if (SpeechRecognition) {
            const recognition = new SpeechRecognition();
            recognition.continuous = true;
            recognition.interimResults = true;
            recognition.lang = 'en-US';

            recognition.onresult = (event) => {
                let transcript = '';
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    if (event.results[i].isFinal) {
                        transcript += event.results[i][0].transcript;
                    }
                }
                if (transcript) {
                    setAnswer(prev => {
                        const newAnswer = prev ? prev + ' ' + transcript : transcript;
                        return newAnswer;
                    });
                }
            };

            recognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
                    setIsListening(false);
                }
            };

            // Use onend to update state cleanly if it stops by itself
            recognition.onend = () => {
                setIsListening(false);
            };

            recognitionRef.current = recognition;
        }

        return () => {
            if (recognitionRef.current) {
                recognitionRef.current.stop();
            }
        };
    }, []);

    const toggleListening = () => {
        if (!recognitionRef.current) {
            alert('Speech recognition not supported in this browser');
            return;
        }

        if (isListening) {
            recognitionRef.current.stop();
            // State update handled in onend
        } else {
            try {
                recognitionRef.current.start();
                setIsListening(true);
            } catch (err) {
                console.error("Error starting speech recognition:", err);
                setIsListening(false);
            }
        }
    };

    const handleSubmitAnswer = async (e) => {
        e.preventDefault();
        if (!answer.trim()) return;

        setLoading(true);

        try {

            const response = await api.submitAnswer(
                sessionData.sessionToken,
                currentQuestion.question_id,
                answer
            );

            // Show feedback
            setFeedback(response.feedback);

            // Check for learning content
            if (response.learning_content) {
                setLearningContent(response.learning_content);
                // Store next question to load after learning
                if (response.next_question) {
                    setPendingQuestion(response.next_question);
                }
                setShowLearning(true);
                setLoading(false);
            } else {
                // No learning mode - proceed to next question after delay
                setTimeout(() => {
                    if (response.interview_completed) {
                        // Interview complete - only when explicitly marked as completed
                        setLoading(false);
                        // Get and show report
                        api.getReport(sessionData.sessionToken)
                            .then(report => {
                                onComplete(report);
                            })
                            .catch(err => console.error('Error fetching report:', err));
                    } else if (response.next_question) {
                        // Move to next question
                        setCurrentQuestion(response.next_question);
                        setAnswer('');
                        setFeedback(null);
                        setLoading(false);
                    } else {
                        // Error case - no next question but not completed
                        console.error("No next question received but interview not completed", response);
                        setLoading(false);
                    }
                }, 3000);
            }
        } catch (error) {
            console.error('Error submitting answer:', error);
            setLoading(false);
        }
    };

    const handleContinueAfterLearning = () => {
        setShowLearning(false);
        setLearningContent(null);
        setFeedback(null);
        setAnswer('');

        // Load the pending question if available
        if (pendingQuestion) {
            setCurrentQuestion(pendingQuestion);
            setPendingQuestion(null);
        }
    };

    const progress = currentQuestion ? (questionHistory.length / currentQuestion.total_questions * 100) : 0;

    if (!currentQuestion) {
        return (
            <div className="interview-container">
                <div className="loading-state">
                    <span className="loading"></span>
                    Preparing your interview...
                </div>
            </div>
        );
    }

    return (
        <div className="interview-container fade-in">
            {/* Header */}
            <div className="interview-header">
                <div className="header-content">
                    <h1>Technical Interview</h1>
                    <p className="subtitle">Answer the questions to the best of your ability</p>
                </div>
                <div className="voice-controls">
                    <label className="toggle-switch">
                        <input
                            type="checkbox"
                            checked={ttsEnabled}
                            onChange={(e) => setTtsEnabled(e.target.checked)}
                        />
                        <span className="toggle-slider"></span>
                        <span className="toggle-label">🔊 Auto-read questions</span>
                    </label>
                </div>
            </div>

            {/* Progress Bar */}
            <div className="progress-section">
                <div className="progress-info">
                    <span className="progress-label">Question {currentQuestion.current_question_number} of {currentQuestion.total_questions}</span>
                    <span className="progress-percent">{Math.round(progress)}% Complete</span>
                </div>
                <div className="progress-bar">
                    <div className="progress-fill" style={{ width: `${progress}%` }}></div>
                </div>
            </div>

            {/* Learning Mode */}
            {showLearning && learningContent && (
                <LearningCard
                    content={learningContent}
                    feedback={feedback}
                    onContinue={handleContinueAfterLearning}
                />
            )}

            {/* Feedback Section */}
            {feedback && !showLearning && (
                <div className="feedback-card card">
                    <div className="feedback-header">
                        <h2>Feedback</h2>
                        <span className={`grade-badge ${feedback.grade >= 4 ? 'grade-excellent' : feedback.grade >= 3 ? 'grade-good' : 'grade-poor'}`}>
                            {feedback.grade}/5
                        </span>
                    </div>
                    <p className="feedback-text">{feedback.feedback}</p>
                    <div className="loading-next">
                        <span className="loading"></span>
                        Loading next question...
                    </div>
                </div>
            )}

            {/* Question and Answer Section */}
            {!showLearning && !feedback && (
                <div className="question-card card">
                    <div className="question-header">
                        <span className="question-label">QUESTION</span>
                        <span className="difficulty-badge">{currentQuestion.difficulty}</span>
                        <button
                            className="btn-icon"
                            onClick={() => {
                                if ('speechSynthesis' in window) {
                                    const utterance = new SpeechSynthesisUtterance(currentQuestion.question_text);
                                    window.speechSynthesis.speak(utterance);
                                }
                            }}
                            title="Read Question"
                        >
                            🔊
                        </button>
                    </div>
                    <p className="question-text">{currentQuestion.question_text}</p>

                    <form onSubmit={handleSubmitAnswer} className="answer-form">
                        <label className="label">Your Answer</label>
                        <textarea
                            className="textarea"
                            value={answer}
                            onChange={(e) => setAnswer(e.target.value)}
                            placeholder="Type your answer here..."
                            rows={8}
                            disabled={loading}
                        />

                        <div className="form-actions">
                            <button
                                type="button"
                                className={`btn ${isListening ? 'btn-danger' : 'btn-secondary'}`}
                                onClick={toggleListening}
                                disabled={loading}
                            >
                                {isListening ? '⏸ Stop Recording' : '🎤 Speak Answer'}
                            </button>

                            <div className="help-text-inline">
                                💡 {isListening ? 'Listening...' : 'Typing enabled'}
                            </div>
                        </div>

                        <button
                            type="submit"
                            className="btn btn-primary btn-large"
                            disabled={loading || !answer.trim()}
                        >
                            {loading ? (
                                <>
                                    <span className="loading"></span>
                                    Analyzing Answer...
                                </>
                            ) : (
                                'Submit Answer →'
                            )}
                        </button>
                    </form>
                </div>
            )}
        </div>
    );
}

export default Interview;
