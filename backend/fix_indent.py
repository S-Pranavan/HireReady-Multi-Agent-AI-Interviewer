# Fix interviewer.py indentation

with open('agents/interviewer.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the problematic line
for i, line in enumerate(lines):
    if 'def grade_answer(' in line:
        # Ensure it has proper indentation (4 spaces)
        if not line.startswith('    def grade_answer('):
            lines[i] = '    def grade_answer(\n'
            print(f"Fixed indentation at line {i+1}")

# Write back
with open('agents/interviewer.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.writelines(lines)

print("Fixed indentation!")
