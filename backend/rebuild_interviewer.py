# Rebuild interviewer.py cleanly from backup

# Read the backup (should be the working version before our changes)
import os

# First, let's just rebuild the generate_intake_question addition properly
backup_content = """\"\"\"
Interviewer Agent - Question Generation and Answer Grading using Gemini.
\"\"\"
import google.generativeai as genai
from typing import Dict, Tuple, Optional
from config import GEMINI_API_KEY, GRADING_RUBRIC
from schemas import JobRole, ExperienceLevel


class InterviewerAgent:
    \"\"\"
    Generates role-specific questions and grades answers using Gemini LLM.
    \"\"\"
    
    def __init__(self, api_key: str = GEMINI_API_KEY):
        \"\"\"Initialize Gemini model\"\"\"
        self.model = None
        if not api_key:
            print("WARNING: GEMINI_API_KEY is missing. Using fallback mode.")
        else:
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel("gemini-flash")
            except Exception as e:
                print(f"Error configuring Gemini: {e}. Using fallback mode.")
    
    def generate_intake_question(
        self,
        role: JobRole,
        experience_level: ExperienceLevel,
        question_number: int = 0
    ) -> str:
        \"\"\"
        Generate intake questions for candidates without CVs.
        These are preliminary questions to understand their background.
        
        Args:
            role: Target job role
            experience_level: Target experience level
            question_number: Which intake question (0-4)
            
        Returns:
            Question text
        \"\"\"
        intake_questions_map = {
            0: "Could you briefly describe your educational background and any relevant certifications?",
            1: f"What programming languages, frameworks, or tools have you worked with that are relevant to {role.value.replace('_', ' ')}?",
            2: f"Can you share a brief summary of your most significant project or work experience related to {role.value.replace('_', ' ')}?",
            3: "What technical skills do you consider yourself most proficient in?",
            4: f"What are you most excited to learn or improve in the {role.value.replace('_', ' ')} role?"
        }
        
        return intake_questions_map.get(question_number, intake_questions_map[0])
    
    def generate_question(
        self,
        role: JobRole,
        experience_level: ExperienceLevel,
        topic: str,
        difficulty: str = "medium",
        cv_context: Optional[str] = None,
        previous_weak_areas: Optional[list] = None,
        skill_gap_context: Optional[Dict] = None
    ) -> str:
        \"\"\"
        Generate a role-specific technical question or introductory question.
        Returns fallback if model is unavailable.
        \"\"\"
        # Fallback if model is missing
        if not self.model:
            if topic == "intro_gathering":
                return "Could you please tell me about your background and recent projects?"
            if topic == "intro_gathering_followup":
                return "Could you provide more specific details about the projects or skills you mentioned?"
            return f"Could you explain your experience with {topic}? Please provide a practical example."

        if topic == "intro_gathering":
            prompt = f\"\"\"You are an interviewer for a {role.value.replace('_', ' ').title()} position at {experience_level.value} level.
The candidate has not provided a CV. 
Generate a friendly, professional opening question asking the candidate to briefly describe their relevant experience and key projects.
Keep it under 50 words.\"\"\"

        elif topic == "intro_gathering_followup":
             prompt = f\"\"\"You are an interviewer gathering requirements for a {role.value.replace('_', ' ').title()} position.
The candidate has provided some initial background: {cv_context[:500] if cv_context else ''}
Generate a follow-up question to clarify their specific skills or a major project they mentioned, to understand their technical depth.
Keep it under 50 words. Do NOT generate a technical quiz question yet.\"\"\"

        else:
            prompt = f\"\"\"You are a technical interviewer for a {role.value.replace('_', ' ').title()} position at {experience_level.value} level.

Generate ONE technical question to evaluate the candidate's knowledge of: {topic}

Requirements:
- Difficulty: {difficulty}
- Question length: 30-50 words
- Make it practical and scenario-based
- Focus on real-world application, not just theory\"\"\"
            
            # Add skill gap context if available
            if skill_gap_context and skill_gap_context.get('missing'):
                missing_skills = skill_gap_context.get('missing', [])
                prompt += f"\\n- This candidate is missing: {', '.join(missing_skills[:5])}"
                prompt += f"\\n- Focus the question specifically on '{topic}' to identify their skill level"

        if cv_context and topic not in ["intro_gathering", "intro_gathering_followup"]:
            prompt += f"\\n- Candidate background: {cv_context[:200]}"
        
        if previous_weak_areas:
            prompt += f"\\n- Consider follow-up on: {', '.join(previous_weak_areas)}"
        
        prompt += "\\n\\nGenerate ONLY the question, no additional text."
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error generating question: {e}")
            if topic == "intro_gathering":
                return "Could you please tell me about your background and recent projects?"
            if topic == "intro_gathering_followup":
                return "Could you provide more specific details about the projects or skills you mentioned?"
            return f"Explain your understanding of {topic} with a practical example."
    
    def grade_answer(
        self,
        question: str,
        candidate_answer: str,
        reference_answer: Optional[str] = None,
        topic: str = ""
    ) -> Tuple[int, str, list, bool]:
        \"\"\"
        Grade a candidate's answer using Gemini.
        Returns (grade, feedback, resources, needs_learning)
        \"\"\"
        if not self.model:
            # Fallback grading (optimistic)
            length_score = min(5, len(candidate_answer.split()) // 10)
            grade = max(2, length_score)
            needs_learning = grade <= 2
            return (grade, "Thank you for your answer. (AI Grading Unavailable - running in offline mode)", [], needs_learning)

        rubric_text = "\\n".join([f"{k}: {v}" for k, v in GRADING_RUBRIC.items()])
        
        prompt = f\"\"\"You are a technical interviewer grading a candidate's answer.

Question: {question}

Candidate's Answer: {candidate_answer}
\"\"\"
        
        if reference_answer:
            prompt += f"\\nReference Answer: {reference_answer}"
        
        prompt += f\"\"\"
        
Grading Rubric:
{rubric_text}

Task:
1.  **Analyze the Answer**: Does it cover the core concept? Is it accurate? Does it show practical understanding?
2.  **Grade (0-5)**: be STRICT. 
    - 5: Perfect, expert-level response with examples.
    - 4: Strong, correct answer but minor missing detail.
    - 3: Competent but basic or theoretical only.
    - 2: Vague, incomplete, or partially incorrect.
    - 1: Mostly incorrect or irrelevant.
    - 0: No answer or "I don't know".
3.  **Feedback**: Provide 2-3 sentences.
    - If incorrect/weak: EXPLAIN exactly what is wrong/missing and provide the CORRECT concept.
    - If correct: Mention one advanced nuance they could add.
4.  **Resources**: If grade < 4, provide 2 specific topics/terms to search for.

Format your response EXACTLY as:
GRADE: [number]
FEEDBACK: [your detailed feedback and explanation]
RESOURCES: [topic 1], [topic 2] (or "None" if grade >= 4)\"\"\"

        try:
            response = self.model.generate_content(prompt)
            grade, feedback, resources = self._parse_grading_response(response.text, topic)
            needs_learning = grade <= 2  # Trigger learning mode for low scores
            return (grade, feedback, resources, needs_learning)
        except Exception as e:
            print(f"Error grading answer: {e}")
            return (2, "Unable to grade automatically. Please review manually.", [], True)  # Trigger learning on error
    
    def _parse_grading_response(self, response_text: str, topic: str) -> Tuple[int, str, list]:
        \"\"\"Parse Gemini's grading response using robust regex\"\"\"
        import re
        
        # Default values
        grade = 2
        feedback = "Unable to parse feedback."
        resources = []

        try:
            # clean formatting asterisks
            clean_text = response_text.replace("**", "")
            
            # Extract Grade
            grade_match = re.search(r"GRADE:\\s*(\\d)", clean_text, re.IGNORECASE)
            if grade_match:
                grade = int(grade_match.group(1))
                grade = max(0, min(5, grade))

            # Extract Feedback (text between FEEDBACK: and RESOURCES: or end)
            feedback_match = re.search(r"FEEDBACK:\\s*(.*?)(?:RESOURCES:|$)", clean_text, re.IGNORECASE | re.DOTALL)
            if feedback_match:
                feedback = feedback_match.group(1).strip()

            # Extract Resources
            resources_match = re.search(r"RESOURCES:\\s*(.*)", clean_text, re.IGNORECASE | re.DOTALL)
            if resources_match:
                resource_text = resources_match.group(1).strip()
                if resource_text.lower() != "none":
                    resources = [r.strip() for r in resource_text.split(",")]

        except Exception as e:
            print(f"Error parsing grading response: {e}")
            
        return (grade, feedback, resources)
    
    def suggest_next_topic(
        self,
        role: JobRole,
        scores: list,
        topics_covered: list
    ) -> str:
        \"\"\"
        Suggest the next topic to evaluate based on progress.
        
        Args:
            role: Target role
            scores: List of scores so far
            topics_covered: Topics already evaluated
            
        Returns:
            Next topic to test
        \"\"\"
        # Simple logic: if average score is low, focus on fundamentals
        avg_score = sum(scores) / len(scores) if scores else 3
        
        # This would ideally query a topic database
        # For now, return a generic topic based on role
        role_topics = {
            JobRole.SOFTWARE_ENGINEER: ["data structures", "algorithms", "system design", "databases"],
            JobRole.FRONTEND_ENGINEER: ["React", "CSS", "JavaScript", "web performance"],
            JobRole.BACKEND_ENGINEER: ["API design", "databases", "caching", "security"],
            JobRole.DATA_ANALYST: ["SQL", "data visualization", "statistics", "Excel"],
        }
        
        topics = role_topics.get(role, ["general programming"])
        
        for topic in topics:
            if topic not in topics_covered:
                return topic
        
        return "advanced concepts"
"""

# Write the clean version
with open('agents/interviewer.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(backup_content)

print("Rebuilt interviewer.py from clean baseline!")
