"""
Report Generator - Creates final Job-Readiness Report.
"""
from typing import List, Dict
from datetime import datetime
from schemas import JobReadinessReport, GapAnalysis
from config import PASSING_SCORE


class ReportGenerator:
    """
    Generates comprehensive job-readiness reports.
    """
    
    def generate_report(
        self,
        candidate_id: str,
        target_role: str,
        experience_level: str,
        questions: List[Dict],
        answers: List[str],
        scores: List[int],
        feedbacks: List[str]
    ) -> JobReadinessReport:
        """
        Generate complete job-readiness report.
        
        Args:
            candidate_id: Unique candidate identifier
            target_role: Target job role
            experience_level: Experience level
            questions: List of questions asked
            answers: List of candidate answers
            scores: List of grades (0-5)
            feedbacks: List of feedback messages
            
        Returns:
            JobReadinessReport object
        """
        overall_score = self._calculate_overall_score(scores)
        strengths = self._identify_strengths(questions, scores)
        weaknesses = self._identify_weaknesses(questions, scores)
        gap_analysis = self._perform_gap_analysis(questions, scores, target_role, experience_level)
        learning_recs = self._generate_learning_recommendations(weaknesses, target_role)
        is_ready = overall_score >= PASSING_SCORE
        
        return JobReadinessReport(
            candidate_id=candidate_id,
            target_role=target_role,
            experience_level=experience_level,
            overall_score=round(overall_score, 2),
            total_questions=len(questions),
            scores=scores,
            strengths=strengths,
            weaknesses=weaknesses,
            gap_analysis=gap_analysis,
            learning_recommendations=learning_recs,
            is_ready=is_ready,
            generated_at=datetime.now()
        )
    
    def _calculate_overall_score(self, scores: List[int]) -> float:
        """
        Calculate weighted average score (0-10 scale)
        Applies slight weighting to later questions (they test deeper understanding)
        """
        if not scores:
            return 0.0
        
        # Apply weights: later questions weighted slightly higher
        total_weight = 0
        weighted_sum = 0
        
        for i, score in enumerate(scores):
            weight = 1.0 + (i * 0.05)  # Each question gets 5% more weight
            weighted_sum += score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def _identify_strengths(self, questions: List[Dict], scores: List[int]) -> List[str]:
        """Identify areas where candidate performed well (score >= 4)"""
        strengths = []
        for i, score in enumerate(scores):
            if score >= 7 and i < len(questions):
                topic = questions[i].get("topic", "General")
                if topic not in strengths:
                    strengths.append(topic)
        
        if not strengths:
            strengths = ["Willingness to learn", "Communication"]
        
        return strengths[:5]
    
    def _identify_weaknesses(self, questions: List[Dict], scores: List[int]) -> List[str]:
        """Identify areas where candidate struggled (score < 3)"""
        weaknesses = []
        for i, score in enumerate(scores):
            if score < 5 and i < len(questions):
                topic = questions[i].get("topic", "General")
                if topic not in weaknesses:
                    weaknesses.append(topic)
        
        return weaknesses[:5]
    
    def _perform_gap_analysis(
        self,
        questions: List[Dict],
        scores: List[int],
        target_role: str,
        experience_level: str
    ) -> List[GapAnalysis]:
        """
        Analyze gaps between current performance and expected level.
        """
        # Base expected scores by level
        base_expected_scores = {
            "intern": 5.0,
            "junior": 6.0,
            "mid_level": 7.0,
            "senior": 8.0
        }
        
        # Define critical skills per role (weighted higher)
        critical_skills = {
            "software_engineer": ["data structures", "algorithms", "system design", "coding"],
            "frontend_engineer": ["javascript", "react", "css", "state management"],
            "backend_engineer": ["api design", "databases", "system design", "security"],
            "data_analyst": ["sql", "statistics", "data visualization", "python"]
        }
        
        expected_base = base_expected_scores.get(experience_level, 3.5)
        role_skills = critical_skills.get(target_role, [])
        
        # Create gap analysis for EACH QUESTION (User requested showing entire 10 questions)
        gaps = []
        for i, score in enumerate(scores):
            if i < len(questions):
                topic = questions[i].get("topic", "General")
                question_text = questions[i].get("question", "")
                
                # Use question number and topic as label to distinguish them
                skill_label = f"Q{i+1}: {topic}"
                
                # Adjust expectation based on whether it's a critical skill
                is_critical = any(skill in topic.lower() for skill in role_skills)
                local_expected = expected_base + (0.5 if is_critical else 0)
                
                # Gap is Expected - Actual
                gap = local_expected - score
                
                # Priority based on gap size and criticality
                if gap > 2.0 or is_critical:
                    priority = "high"
                elif gap > 1.0:
                    priority = "medium"
                else:
                    priority = "low"
                
                # Even if user scored well (gap <= 0), we show it as per requirement "show entire 10 questions"
                # If score > expected, gap is negative, showing they exceeded expectations.
                
                gaps.append(GapAnalysis(
                    skill=skill_label,
                    current_score=float(score),
                    expected_score=local_expected,
                    gap=round(gap, 2),
                    priority=priority
                ))
        
        # Sort by gap (highest first)
        gaps.sort(key=lambda x: x.gap, reverse=True)
        return gaps
    
    
    def _generate_learning_recommendations(
        self,
        weaknesses: List[str],
        target_role: str
    ) -> List[Dict[str, str]]:
        """
        Generate personalized learning recommendations using RAG knowledge base.
        """
        recommendations = []
        
        # Try to get learning content from RAG for each weakness
        try:
            from agents.specialist import SpecialistAgent
            from rag.chroma_client import get_chroma_client
            
            specialist = SpecialistAgent(chroma_client=get_chroma_client())
            
            for topic in weaknesses[:5]:  # Top 5 weaknesses
                try:
                    # Get RAG-based learning content
                    content = specialist.generate_learning_content(
                        topic=topic,
                        question=f"Learn {topic} for {target_role.replace('_', ' ')} role",
                        role=target_role
                    )
                    
                    resources = content.get('resources', [])
                    if resources:
                        valid_resources = []
                        for r in resources:
                            url = r.get('url', '')
                            # Filter out empty URLs, Google Search generic links (unless fallback is needed), and ensure http
                            if url.startswith('http') and 'google.com/search' not in url:
                                valid_resources.append(r)
                        
                        # If no "good" resources, allow search links as last resort
                        if not valid_resources:
                             valid_resources = [r for r in resources if r.get('url', '').startswith('http')]
                             
                        for resource in valid_resources[:3]:  # Top 3 valid resources per topic
                            recommendations.append({
                                "topic": topic,
                                "title": resource.get('title', f"Learn {topic}"),
                                "url": resource.get('url', ''),
                                "description": content.get('explanation', '')[:150]
                            })
                except Exception as e:
                    print(f"Error getting resources for {topic}: {e}")
                    
        except Exception as e:
            print(f"Error in learning recommendations: {e}")
        
        # Add role-specific resources
        role_resources = {
            "software_engineer": {
                "title": "Software Engineering Roadmap",
                "url": "https://roadmap.sh/software-engineering",
                "description": "Complete software engineering learning path"
            },
            "frontend_engineer": {
                "title": "Frontend Developer Roadmap",
                "url": "https://roadmap.sh/frontend",
                "description": "Modern frontend development guide"
            },
            "backend_engineer": {
                "title": "Backend Developer Roadmap",
                "url": "https://roadmap.sh/backend",
                "description": "Backend development best practices"
            }
        }
        
        if target_role in role_resources:
            recommendations.append({
                "topic": "Overall Development",
                **role_resources[target_role]
            })
        
        return recommendations[:10]  # Limit to 10 recommendations

    
    def format_report_text(self, report: JobReadinessReport) -> str:
        """
        Format report as readable text.
        """
        divider = "=" * 60
        
        text = f"""
{divider}
JOB READINESS REPORT
{divider}

Candidate ID: {report.candidate_id}
Target Role: {report.target_role.replace('_', ' ').title()}
Experience Level: {report.experience_level.replace('_', ' ').title()}
Assessment Date: {report.generated_at.strftime('%Y-%m-%d %H:%M')}

{divider}
OVERALL SCORE: {report.overall_score}/10.0
STATUS: {'✓ READY' if report.is_ready else '✗ NEEDS IMPROVEMENT'}
{divider}

Questions Attempted: {report.total_questions}
Score Breakdown: {', '.join(map(str, report.scores))}

STRENGTHS:
{chr(10).join(f'  ✓ {s}' for s in report.strengths)}

AREAS FOR IMPROVEMENT:
{chr(10).join(f'  • {w}' for w in report.weaknesses)}

{divider}
GAP ANALYSIS
{divider}
"""
        for gap in report.gap_analysis:
            text += f"""
Skill: {gap.skill}
  Current: {gap.current_score}/10.0
  Expected: {gap.expected_score}/10.0
  Gap: {gap.gap} ({gap.priority.upper()} priority)
"""
        
        text += f"""
{divider}
RECOMMENDED LEARNING PATH
{divider}
"""
        for i, rec in enumerate(report.learning_recommendations, 1):
            text += f"""
{i}. {rec['title']}
   Topic: {rec['topic']}
   URL: {rec['url']}
   {rec.get('description', '')}
"""
        
        text += f"\n{divider}\n"
        return text
