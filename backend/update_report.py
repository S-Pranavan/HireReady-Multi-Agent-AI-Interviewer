# Enhance report.py to use 0-10 scale and weighted metrics

with open('agents/report.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Update _calculate_overall_score to use weighted metrics
old_calc = '''    def _calculate_overall_score(self, scores: List[int]) -> float:
        """Calculate weighted average score"""
        if not scores:
            return 0.0
        return sum(scores) / len(scores)'''

new_calc = '''    def _calculate_overall_score(self, scores: List[int]) -> float:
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
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0'''

content = content.replace(old_calc, new_calc)

# Update score thresholds for 0-10 scale
content = content.replace(
    'if score >= 4 and i < len(questions):',
    'if score >= 7 and i < len(questions):'  # 70% threshold for strengths
)

content = content.replace(
    'if score < 3 and i < len(questions):',
    'if score < 5 and i < len(questions):'  # Below 50% for weaknesses
)

# Update gap analysis for 0-10 scale
content = content.replace(
    '"intern": 3.0,',
    '"intern": 5.0,'
)
content = content.replace(
    '"junior": 3.5,',
    '"junior": 6.0,'
)
content = content.replace(
    '"mid_level": 4.0,',
    '"mid_level": 7.0,'
)
content = content.replace(
    '"senior": 4.5',
    '"senior": 8.0'
)

# Update overall score format in text report
content = content.replace(
    'OVERALL SCORE: {report.overall_score}/5.0',
    'OVERALL SCORE: {report.overall_score}/10.0'
)
content = content.replace(
    'Current: {gap.current_score}/5.0',
    'Current: {gap.current_score}/10.0'
)
content = content.replace(
    'Expected: {gap.expected_score}/5.0',
    'Expected: {gap.expected_score}/10.0'
)

# Write back
with open('agents/report.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("Enhanced report.py with 0-10 scale and weighted scoring!")
