# Update interviewer.py grade_answer method for 0-10 scale

with open('agents/interviewer.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the grade_answer method with enhanced version
old_method_start = '    def grade_answer('
old_method_signature = '''    def grade_answer(
        self,
        question: str,
        candidate_answer: str,
        reference_answer: Optional[str] = None,
        topic: str = ""
    ) -> Tuple[int, str, list, bool]:'''

new_method = '''    def grade_answer(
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
        if len(answer_lower) < 10 or any(keyword in answer_lower for keyword in IRRELEVANT_KEYWORDS):
            return (
                0,
                "This answer appears to be off-topic or insufficient. Please provide a detailed technical response.",
                {"accuracy": 0, "depth": 0, "relevance": 0, "total": 0},
                [],
                True
            )
        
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
            print(f"Error grading answer: {e}")
            return (5, "Unable to grade automatically.", {"accuracy": 2, "depth": 2, "relevance": 1, "total": 5}, [], True)'''

# Replace the method
content = content.replace(old_method_signature, new_method)

# Write back
with open('agents/interviewer.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("interviewer.py grade_answer() updated!")
