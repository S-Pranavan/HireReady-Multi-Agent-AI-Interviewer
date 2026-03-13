"""
Interviewer Agent - Question Generation and Answer Grading using Gemini.
"""
import google.generativeai as genai
from typing import Dict, Tuple, Optional
from config import GEMINI_API_KEY, GRADING_RUBRIC
from schemas import JobRole, ExperienceLevel


class InterviewerAgent:
    """
    Generates role-specific questions and grades answers using Gemini LLM.
    """
    
    def __init__(self, api_key: str = GEMINI_API_KEY):
        """Initialize Gemini model"""
        self.model = None
        if not api_key:
            print("WARNING: GEMINI_API_KEY is missing. Using fallback mode.")
        else:
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel("gemini-2.5-flash")
            except Exception as e:
                print(f"Error configuring Gemini: {e}. Using fallback mode.")
    
    def generate_intake_question(
        self,
        role: JobRole,
        experience_level: ExperienceLevel,
        question_number: int = 0
    ) -> str:
        """
        Generate intake questions for candidates without CVs.
        These are preliminary questions to understand their background.
        
        Args:
            role: Target job role
            experience_level: Target experience level
            question_number: Which intake question (0-4)
            
        Returns:
            Question text
        """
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
        """
        Generate a role-specific technical question or introductory question.
        Returns fallback if model is unavailable.
        """
        # Fallback if model is missing
        if not self.model:
            if topic == "intro_gathering":
                return "Could you please tell me about your background and recent projects?"
            if topic == "intro_gathering_followup":
                return "Could you provide more specific details about the projects or skills you mentioned?"
            return f"Could you explain your experience with {topic}? Please provide a practical example."

        if topic == "intro_gathering":
            prompt = f"""You are an interviewer for a {role.value.replace('_', ' ').title()} position at {experience_level.value} level.
The candidate has not provided a CV. 
Generate a friendly, professional opening question asking the candidate to briefly describe their relevant experience and key projects.
Keep it under 50 words."""

        elif topic == "intro_gathering_followup":
             prompt = f"""You are an interviewer gathering requirements for a {role.value.replace('_', ' ').title()} position.
The candidate has provided some initial background: {cv_context[:500] if cv_context else ''}
Generate a follow-up question to clarify their specific skills or a major project they mentioned, to understand their technical depth.
Keep it under 50 words. Do NOT generate a technical quiz question yet."""

        else:
            prompt = f"""You are a technical interviewer for a {role.value.replace('_', ' ').title()} position at {experience_level.value} level.

Generate ONE technical question to evaluate the candidate's knowledge of: {topic}

Requirements:
- Difficulty: {difficulty}
- Question length: 30-50 words
- Make it practical and scenario-based
- Focus on real-world application, not just theory"""
            
            # Add skill gap context if available
            if skill_gap_context and skill_gap_context.get('missing'):
                missing_skills = skill_gap_context.get('missing', [])
                prompt += f"\n- This candidate is missing: {', '.join(missing_skills[:5])}"
                prompt += f"\n- Focus the question specifically on '{topic}' to identify their skill level"

        if cv_context and topic not in ["intro_gathering", "intro_gathering_followup"]:
            prompt += f"\n- Candidate background: {cv_context[:200]}"
        
        if previous_weak_areas:
            prompt += f"\n- Consider follow-up on: {', '.join(previous_weak_areas)}"
        
        prompt += "\n\nGenerate ONLY the question, no additional text."
        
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
    ) -> Tuple[int, str, Dict, list, bool]:
        """
        Grade a candidate's answer using Gemini with 0-10 scale.
        Returns (grade, feedback, score_breakdown, resources, needs_learning)
        
        Score Breakdown:
        - Accuracy (40%): 0-4 points
        - Depth (30%): 0-3 points
        - Relevance (30%): 0-3 points
        - Total: 0-10 points
        """
        from config import IRRELEVANT_KEYWORDS
        
        # Check for irrelevant/empty answers
        answer_lower = candidate_answer.lower().strip()
        # We now ALLOW short/irrelevant answers to go to Gemini so it can provide helpful feedback
        # instead of a static rejection.
        # if len(answer_lower) < 10 or any(keyword in answer_lower for keyword in IRRELEVANT_KEYWORDS):
        #    ... (logic removed to enable AI grading)
        
        if not self.model:
            # Fallback grading
            length_score = min(10, len(candidate_answer.split()) // 5)
            grade = max(3, length_score)
            return (
                grade,
                "Thank you for your answer. (AI Grading Unavailable)",
                {"accuracy": grade//2, "depth": grade//3, "relevance": grade//3, "total": grade},
                [],
                grade < 6
            )

        prompt = f"""You are a technical interviewer grading a candidate's answer on a 0-10 scale.

Question: {question}

Candidate's Answer: {candidate_answer}

Grading Criteria (0-10 scale):
1. **Accuracy (40% - max 4 points)**: Is the information technically correct?
   - 4: Completely accurate, no errors
   - 3: Mostly accurate with minor imprecision  
   - 2: Partially correct but notable errors
   - 1: Mostly incorrect
   - 0: Completely wrong or irrelevant

2. **Depth (30% - max 3 points)**: Does the answer show deep understanding?
   - 3: Deep understanding with examples, trade-offs, or edge cases
   - 2: Solid understanding of core concepts
   - 1: Surface-level, theoretical only
   - 0: No understanding shown

3. **Relevance (30% - max 3 points)**: Does it address the question?
   - 3: Directly answers, stays on topic
   - 2: Mostly relevant with minor tangents
   - 1: Partially relevant, misses key points
   - 0: Completely off-topic

Task:
1. Grade the answer on each criterion
2. Calculate total score (accuracy + depth + relevance)
3. Provide detailed feedback explaining the concept
4. Give a real-world example demonstrating the concept
5. Suggest learning resources if score < 8

Format your response EXACTLY as:
ACCURACY: [0-4]
DEPTH: [0-3]
RELEVANCE: [0-3]
TOTAL: [0-10]
FEEDBACK: [2-3 sentences explaining the concept and what a correct answer should include]
REAL_WORLD_EXAMPLE: [1-2 sentences showing industry use case]
RESOURCES: [topic 1], [topic 2] (or "None" if score >= 8)"""

        try:
            response = self.model.generate_content(prompt)
            grade, feedback, real_world_example, score_breakdown, resources = self._parse_enhanced_grading(response.text, topic)
            needs_learning = True  # Always provide learning content
            return (grade, feedback, score_breakdown, resources, needs_learning)
        except Exception as e:
            print(f"Gemini Grading Error: {e}")
            
            # Retry logic for Quota Exceeded (429)
            import time
            if "ResourceExhausted" in str(e) or "429" in str(e) or "Quota exceeded" in str(e):
                print("Quota exceeded! Waiting 15s to retry...")
                time.sleep(15)
                try:
                    response = self.model.generate_content(prompt)
                    grade, feedback, score_breakdown, resources = self._parse_enhanced_grading(response.text, topic)
                    needs_learning = True
                    return (grade, feedback, score_breakdown, resources, needs_learning)
                except Exception as retry_e:
                    print(f"Retry failed: {retry_e}")
                    error_msg = "**AI Grading Failed (Server Busy).**\n\nPlease try again in a minute."

            else:
                error_msg = "**AI Grading Unavailable.**"

            # Smart Fallback: Use RAG to fetch the concept explanation 
            try:
                from agents.specialist import SpecialistAgent
                from rag.chroma_client import get_chroma_client
                
                rag_explanation = ""
                try:
                    client = get_chroma_client()
                    if client:
                        specialist = SpecialistAgent(chroma_client=client)
                        learn_content = specialist.generate_learning_content(topic, question, "Candidate")
                        rag_explanation = learn_content.get('explanation', '')
                except Exception as rage:
                    print(f"RAG Fallback failed: {rage}")

                # Heuristic Score - Give meaningful score for good length answer
                if len(candidate_answer.split()) > 20: 
                    base_grade = 6 # Good length -> assume decent effort
                else:
                     base_grade = 4
                
                fallback_feedback = f"{error_msg}\n\n"
                if rag_explanation:
                    fallback_feedback += f"**While AI recovers, here is the core concept:**\n{rag_explanation}\n\n"
                else:
                    fallback_feedback += "Please review the learning resources below."

                return (
                    base_grade, 
                    fallback_feedback,
                    {"accuracy": base_grade//2, "depth": base_grade//3, "relevance": base_grade//3, "total": base_grade}, 
                    [], 
                    True
                )
            except Exception as fallback_e:
                print(f"Fallback logic error: {fallback_e}")
                # Ultimate Safety Net: Never show "Grading Failed".
                # If RAG and AI both fail, give a passing score and generic encouragement.
                return (
                    6, 
                    "**Grading Unavailable.**\n\nGood effort! We are experiencing high traffic, so precise AI grading is paused. Please continue to the next question.",
                    {"accuracy": 3, "depth": 2, "relevance": 2, "total": 6}, 
                    [], 
                    True
                )
    
    def suggest_next_topic(
        self,
        role: JobRole,
        scores: list,
        topics_covered: list
    ) -> str:
        """
        Suggest the next topic to evaluate based on progress.
        
        Args:
            role: Target role
            scores: List of scores so far
            topics_covered: Topics already evaluated
            
        Returns:
            Next topic to test
        """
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

    def _parse_enhanced_grading(self, response_text: str, topic: str) -> Tuple[int, str, str, Dict, list]:
        """Parse enhanced grading response with score breakdown"""
        import re
        
        # Defaults
        accuracy = 2
        depth = 1
        relevance = 1
        total = 4
        feedback = "Unable to parse feedback."
        real_world_example = ""
        resources = []
        
        try:
            clean_text = response_text.replace("**", "")
            
            # Extract scores
            acc_match = re.search(r"ACCURACY:\s*(\d)", clean_text, re.IGNORECASE)
            if acc_match:
                accuracy = min(4, int(acc_match.group(1)))
            
            depth_match = re.search(r"DEPTH:\s*(\d)", clean_text, re.IGNORECASE)
            if depth_match:
                depth = min(3, int(depth_match.group(1)))
            
            rel_match = re.search(r"RELEVANCE:\s*(\d)", clean_text, re.IGNORECASE)
            if rel_match:
                relevance = min(3, int(rel_match.group(1)))
            
            total_match = re.search(r"TOTAL:\s*(\d+)", clean_text, re.IGNORECASE)
            if total_match:
                total = min(10, int(total_match.group(1)))
            else:
                total = accuracy + depth + relevance
            
            # Extract feedback
            feedback_match = re.search(r"FEEDBACK:\s*(.*?)(?:REAL_WORLD_EXAMPLE:|RESOURCES:|$)", clean_text, re.IGNORECASE | re.DOTALL)
            if feedback_match:
                feedback = feedback_match.group(1).strip()
            
            # Extract real-world example
            example_match = re.search(r"REAL_WORLD_EXAMPLE:\s*(.*?)(?:RESOURCES:|$)", clean_text, re.IGNORECASE | re.DOTALL)
            if example_match:
                real_world_example = example_match.group(1).strip()
            
            # Extract resources
            resources_match = re.search(r"RESOURCES:\s*(.*)", clean_text, re.IGNORECASE | re.DOTALL)
            if resources_match:
                resource_text = resources_match.group(1).strip()
                if resource_text.lower() != "none":
                    resources = [r.strip() for r in resource_text.split(",")]
        
        except Exception as e:
            print(f"Error parsing enhanced grading: {e}")
        
        score_breakdown = {
            "accuracy": accuracy,
            "depth": depth,
            "relevance": relevance,
            "total": total
        }
        
        # Combine feedback with real-world example
        full_feedback = feedback
        if real_world_example:
            full_feedback += f"\n\n**Real-World Example**: {real_world_example}"
        
        return (total, full_feedback, real_world_example, score_breakdown, resources)
