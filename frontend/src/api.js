const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = {
  // Upload CV
  // Upload CV (File or Text)
  uploadCV: async (data) => {
    // data can be { cvText, cvFile, targetRole, experienceLevel, noCv }
    const formData = new FormData();
    formData.append('target_role', data.targetRole);
    formData.append('experience_level', data.experienceLevel);

    if (data.noCv) {
      formData.append('no_cv', 'true');
    } else if (data.cvFile) {
      formData.append('cv_file', data.cvFile);
    } else if (data.cvText) {
      formData.append('cv_text', data.cvText);
    }

    const response = await fetch(`${API_BASE_URL}/api/upload-cv`, {
      method: 'POST',
      // No Content-Type header needed for FormData; browser sets it with boundary
      body: formData,
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Failed to upload CV');
    }

    return response.json();
  },

  // Start interview
  startInterview: async (candidateId, targetRole, experienceLevel = 'junior') => {
    const response = await fetch(`${API_BASE_URL}/api/start-interview`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        candidate_id: candidateId,
        target_role: targetRole,
        experience_level: experienceLevel
      }),
    });

    if (!response.ok) {
      throw new Error('Failed to start interview');
    }

    return response.json();
  },

  // Submit answer
  submitAnswer: async (sessionToken, questionId, answerText) => {
    const response = await fetch(`${API_BASE_URL}/api/answer`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        session_token: sessionToken,
        question_id: questionId,
        answer_text: answerText,
        is_audio: false
      }),
    });

    if (!response.ok) {
      throw new Error('Failed to submit answer');
    }

    return response.json();
  },

  // Get report
  getReport: async (sessionToken) => {
    const response = await fetch(`${API_BASE_URL}/api/report/${sessionToken}`);

    if (!response.ok) {
      throw new Error('Failed to get report');
    }

    return response.json();
  },

  // Get session status
  getSessionStatus: async (sessionToken) => {
    const response = await fetch(`${API_BASE_URL}/api/session/${sessionToken}`);

    if (!response.ok) {
      throw new Error('Failed to get session status');
    }

    return response.json();
  }
};

export const JOB_ROLES = [
  { value: 'software_engineer', label: 'Software Engineer' },
  { value: 'backend_engineer', label: 'Backend Engineer' },
  { value: 'frontend_engineer', label: 'Frontend Engineer' },
  { value: 'devops_engineer', label: 'DevOps Engineer' },
  { value: 'data_analyst', label: 'Data Analyst' },
  { value: 'data_scientist', label: 'Data Scientist' },
  { value: 'ml_engineer', label: 'ML Engineer' },
  { value: 'qa_engineer', label: 'QA Engineer' },
];

export const EXPERIENCE_LEVELS = [
  { value: 'intern', label: 'Intern' },
  { value: 'junior', label: 'Junior' },
  { value: 'mid_level', label: 'Mid-Level' },
  { value: 'senior', label: 'Senior' },
];
