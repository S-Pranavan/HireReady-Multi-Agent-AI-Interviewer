# Script to update interviewer.py

with open('agents/interviewer.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add the Dict import if not present
if 'from typing import Dict' not in content:
    content = content.replace(
        'from typing import Dict, Tuple, Optional',
        'from typing import Dict, Tuple, Optional'
    )
    # If the import line doesn't have Dict, add it
    if 'Dict' not in content.split('\n')[4]:  # Line 5 should be imports
        content = content.replace(
            'from typing import Tuple, Optional',
            'from typing import Dict, Tuple, Optional'
        )

# 1. Add generate_intake_question method after __init__
init_end = content.find('def generate_question(')
if init_end > 0:
    intake_method = '''    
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
    
'''
    content = content[:init_end] + intake_method + content[init_end:]

# 2. Update generate_question signature to add skill_gap_context
content = content.replace(
    '''    def generate_question(
        self,
        role: JobRole,
        experience_level: ExperienceLevel,
        topic: str,
        difficulty: str = "medium",
        cv_context: Optional[str] = None,
        previous_weak_areas: Optional[list] = None
    ) -> str:''',
    '''    def generate_question(
        self,
        role: JobRole,
        experience_level: ExperienceLevel,
        topic: str,
        difficulty: str = "medium",
        cv_context: Optional[str] = None,
        previous_weak_areas: Optional[list] = None,
        skill_gap_context: Optional[Dict] = None
    ) -> str:'''
)

# 3. Add skill gap context logic in the prompt generation
# Find the else block for technical questions
old_prompt = '''        else:
            prompt = f"""You are a technical interviewer for a {role.value.replace('_', ' ').title()} position at {experience_level.value} level.

Generate ONE technical question to evaluate the candidate's knowledge of: {topic}

Requirements:
- Difficulty: {difficulty}
- Question length: 30-50 words
- Make it practical and scenario-based
- Focus on real-world application, not just theory"""'''

new_prompt = '''        else:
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
                prompt += f"\\n- This candidate is missing: {', '.join(missing_skills[:5])}"
                prompt += f"\\n- Focus the question specifically on '{topic}' to identify their skill level"'''

content = content.replace(old_prompt, new_prompt)

# Write back
with open('agents/interviewer.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("interviewer.py updated successfully!")
