"""
Skill Gap Analyzer - Core utility for calculating candidate skill gaps.

This module provides functions to:
1. Extract skills from CV text using keyword extraction
2. Extract skills from intake question responses
3. Fetch job requirements for a given role and level
4. Calculate the skill gap (Required - Candidate skills)
5. Prioritize gap topics for question generation
"""

import json
import os
import re
from typing import List, Dict, Set
from pathlib import Path


def get_job_requirements(role: str, level: str) -> Dict:
    """
    Fetch job requirements for a specific role and experience level.
    
    Args:
        role: Job role (e.g., 'backend_engineer', 'data_scientist')
        level: Experience level (e.g., 'intern', 'junior', 'mid_level', 'senior')
        
    Returns:
        Dictionary with required_skills, competency_level, and description
    """
    # Load job requirements
    script_dir = Path(__file__).parent.parent
    requirements_path = script_dir / "knowledge" / "job_requirements.json"
    
    try:
        with open(requirements_path, 'r', encoding='utf-8') as f:
            all_requirements = json.load(f)
        
        # Normalize role name (convert to lowercase with underscores)
        role_key = role.lower().replace(' ', '_').replace('-', '_')
        level_key = level.lower().replace(' ', '_').replace('-', '_')
        
        if role_key in all_requirements and level_key in all_requirements[role_key]:
            return all_requirements[role_key][level_key]
        else:
            print(f"Warning: Requirements not found for {role_key}/{level_key}")
            return {
                "required_skills": [],
                "competency_level": "Unknown",
                "description": f"{role} at {level} level"
            }
    except FileNotFoundError:
        print(f"Warning: Job requirements file not found at {requirements_path}")
        return {
            "required_skills": [],
            "competency_level": "Unknown",
            "description": f"{role} at {level} level"
        }
    except Exception as e:
        print(f"Error loading job requirements: {e}")
        return {
            "required_skills": [],
            "competency_level": "Unknown",
            "description": f"{role} at {level} level"
        }


def extract_skills_from_cv(cv_text: str) -> List[str]:
    """
    Extract skills from CV text using keyword matching.
    
    Args:
        cv_text: CV content as text
        
    Returns:
        List of detected skills
    """
    if not cv_text or len(cv_text.strip()) < 50:
        return []
    
    # Common technical skills to search for (lowercase for case-insensitive matching)
    skill_keywords = {
        # Programming Languages
        'python', 'javascript', 'java', 'c++', 'c#', 'go', 'rust', 'ruby', 'php', 'typescript',
        'swift', 'kotlin', 'scala', 'r programming', 'matlab',
        
        # Web Technologies
        'html', 'css', 'react', 'vue', 'angular', 'node.js', 'express', 'django', 'flask',
        'fastapi', 'spring boot', 'asp.net', 'jquery', 'bootstrap', 'tailwind',
        
        # Databases
        'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'cassandra', 'dynamodb',
        'oracle', 'sqlite', 'elasticsearch', 'neo4j',
        
        # Cloud & DevOps
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'gitlab ci', 'github actions',
        'terraform', 'ansible', 'chef', 'puppet', 'circleci',
        
        # Data Science & ML
        'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn', 'pandas',
        'numpy', 'matplotlib', 'seaborn', 'keras', 'nlp', 'computer vision', 'data analysis',
        
        # General Skills
        'git', 'rest api', 'graphql', 'microservices', 'agile', 'scrum',  'ci/cd', 'testing',
        'unit testing', 'integration testing', 'tdd', 'bdd', 'security', 'performance optimization',
        
        # Specific Concepts
        'authentication', 'authorization', 'oauth', 'jwt', 'caching', 'design patterns',
        'system design', 'data structures', 'algorithms', 'object-oriented programming',
        'functional programming', 'responsive design', 'accessibility', 'web accessibility'
    }
    
    cv_lower = cv_text.lower()
    detected_skills = []
    
    for skill in skill_keywords:
        # Use word boundaries to avoid partial matches
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, cv_lower):
            detected_skills.append(skill.title())  # Capitalize for consistency
    
    # Remove duplicates and sort
    detected_skills = sorted(list(set(detected_skills)))
    
    return detected_skills


def extract_skills_from_intake(intake_responses: List[str]) -> List[str]:
    """
    Extract skills from intake question responses.
    
    Args:
        intake_responses: List of answers to intake questions
        
    Returns:
        List of detected skills
    """
    if not intake_responses:
        return []
    
    # Combine all responses
    combined_text = " ".join(intake_responses)
    
    # Reuse CV extraction logic
    return extract_skills_from_cv(combined_text)


def calculate_skill_gap(required_skills: List[str], candidate_skills: List[str]) -> Dict:
    """
    Calculate the skill gap between required and candidate skills.
    
    Args:
        required_skills: Skills required for the role
        candidate_skills: Skills the candidate has
        
    Returns:
        Dictionary with:
        - missing: Skills the candidate lacks
        - present: Skills the candidate has
        - gap_percentage: Percentage of missing skills (0.0 to 1.0)
    """
    # Normalize skills to lowercase for comparison
    required_set = {skill.lower() for skill in required_skills}
    candidate_set = {skill.lower() for skill in candidate_skills}
    
    # Find missing skills
    missing_skills = required_set - candidate_set
    present_skills = required_set & candidate_set
    
    # Calculate gap percentage
    total_required = len(required_set)
    if total_required == 0:
        gap_percentage = 0.0
    else:
        gap_percentage = len(missing_skills) / total_required
    
    return {
        "missing": sorted(list(missing_skills)),
        "present": sorted(list(present_skills)),
        "total_required": total_required,
        "total_present": len(present_skills),
        "total_missing": len(missing_skills),
        "gap_percentage": round(gap_percentage, 2)
    }


def prioritize_gap_topics(skill_gap: Dict, role: str) -> List[str]:
    """
    Prioritize topics from the skill gap for question generation.
    
    Args:
        skill_gap: Gap dictionary from calculate_skill_gap
        role: Target job role
        
    Returns:
        Ordered list of topic names to focus on
    """
    missing_skills = skill_gap.get("missing", [])
    
    if not missing_skills:
        # If no gaps, return general topics for the role
        role_topics = {
            "backend_engineer": ["REST API", "databases", "caching", "API security"],
            "software_engineer": ["clean code", "testing", "design patterns", "debugging"],
            "frontend_engineer": ["react", "css", "responsive design", "state management"],
            "devops_engineer": ["docker", "ci/cd", "kubernetes", "cloud"],
            "data_analyst": ["sql", "visualization", "statistics", "dashboards"],
            "data_scientist": ["machine learning", "python", "feature engineering", "model evaluation"],
            "ml_engineer": ["pytorch", "model training", "api development", "optimization"],
            "qa_engineer": ["test automation", "api testing", "test strategy", "ci/cd integration"]
        }
        
        role_key = role.lower().replace(' ', '_')
        return role_topics.get(role_key, ["general programming", "problem solving", "system design"])
    
    # Prioritize based on importance (basic skills first, then advanced)
    # Map skills to priority levels
    basic_skills = {'git', 'http', 'sql', 'javascript', 'python', 'html', 'css', 'linux'}
    intermediate_skills = {'rest api', 'testing', 'docker', 'react', 'vue', 'databases'}
    
    prioritized = []
    
    # Add basic missing skills first
    for skill in missing_skills:
        skill_lower = skill.lower()
        if any(basic in skill_lower for basic in basic_skills):
            prioritized.append(skill)
    
    # Add intermediate skills
    for skill in missing_skills:
        skill_lower = skill.lower()
        if skill not in prioritized and any(inter in skill_lower for inter in intermediate_skills):
            prioritized.append(skill)
    
    # Add remaining skills
    for skill in missing_skills:
        if skill not in prioritized:
            prioritized.append(skill)
    
    return prioritized if prioritized else missing_skills


# Example usage and testing
if __name__ == "__main__":
    # Test get_job_requirements
    print("=== Testing Job Requirements ===")
    req = get_job_requirements("backend_engineer", "junior")
    print(f"Required skills for Backend Engineer (Junior): {req['required_skills']}")
    print(f"Gap percentage example: {req}")
    
    # Test extract_skills_from_cv
    print("\n=== Testing CV Skill Extraction ===")
    sample_cv = """
    John Doe - Software Engineer
    
    Skills: Python, JavaScript, React, Node.js, MongoDB, Docker, Git, REST API
    
    Experience:
    - Built web applications using Django and React
    - Implemented CI/CD pipelines with GitHub Actions
    - Worked with PostgreSQL and Redis for caching
    """
    
    extracted = extract_skills_from_cv(sample_cv)
    print(f"Extracted skills: {extracted}")
    
    # Test calculate_skill_gap
    print("\n=== Testing Skill Gap Calculation ===")
    required = req['required_skills']
    gap = calculate_skill_gap(required, extracted)
    print(f"Skill Gap Analysis:")
    print(f"  Missing skills: {gap['missing']}")
    print(f"  Present skills: {gap['present']}")
    print(f"  Gap percentage: {gap['gap_percentage'] * 100}%")
    
    # Test prioritize_gap_topics
    print("\n=== Testing Topic Prioritization ===")
    topics = prioritize_gap_topics(gap, "backend_engineer")
    print(f"Prioritized topics for questions: {topics}")
