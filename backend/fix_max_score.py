# Fix config.py to properly add MAX_SCORE

with open('config.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add MAX_SCORE and update grading if not present
if 'MAX_SCORE' not in content:
    # Add after MIN_QUESTIONS
    content = content.replace(
        'MIN_QUESTIONS = 5',
        '''MIN_QUESTIONS = 5
MAX_SCORE = 10  # 0-10 scale'''
    )
    
    # Update PASSING_SCORE
    content = content.replace(
        'PASSING_SCORE = 3.0  # Average score needed for "ready"',
        'PASSING_SCORE = 6  # 60% threshold (out of 10)'
    )

# Write back
with open('config.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("Added MAX_SCORE to config.py!")
