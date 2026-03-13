# Update config.py with 0-10 scale

with open('config.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the grading rubric section and replace it
new_config = []
skip_until = None

for i, line in enumerate(lines):
    if '# Interview Configuration' in line or 'MAX_QUESTIONS = 10' in line:
        # Start replacement
        new_config.append(line)
        if 'MAX_QUESTIONS' in line:
            new_config.append('MIN_QUESTIONS = 5\n')
        # Add the new grading configuration
        if 'PASSING_SCORE' in lines[i+1] if i+1 < len(lines) else False:
            skip_until = 'GRADING_RUBRIC'
            # Skip old grading config
            continue
    elif skip_until and (skip_until in line or '# PII Patterns' in line or 'PII_PATTERNS' in line):
        # End of grading section, add new content
        new_grading = '''
#  Grading Configuration (0-10 Scale)
MAX_SCORE = 10
PASSING_SCORE = 6  # 60% threshold

# Scoring Breakdown (Total: 10 points)
GRADING_RUBRIC = {
    "Accuracy": {"weight": 0.4, "max": 4, "description": "Technical correctness"},
    "Depth": {"weight": 0.3, "max": 3, "description": "Understanding beyond surface level"},
    "Relevance": {"weight": 0.3, "max": 3, "description": "Directly addresses the question"}
}

# Irrelevant Answer Detection
IRRELEVANT_KEYWORDS = ["i don't know", "no idea", "not sure", "skip", "pass"]

'''
        new_config.append(new_grading)
        new_config.append(line)
        skip_until = None
    elif skip_until:
        # Skip lines in grading rubric
        continue
    else:
        new_config.append(line)

# Write back
with open('config.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.writelines(new_config)

print("config.py updated with 0-10 scale!")
