# More aggressive fix for interviewer.py

with open('agents/interviewer.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the problematic section and replace with proper indentation
# The issue is likely inconsistent spacing/tabs

# Replace the entire grade_answer method signature area
content = content.replace('     def grade_answer(', '    def grade_answer(')
content = content.replace('\t    def grade_answer(', '    def grade_answer(')
content = content.replace('\tdef grade_answer(', '    def grade_answer(')

# Write  back
with open('agents/interviewer.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("Fixed!")
