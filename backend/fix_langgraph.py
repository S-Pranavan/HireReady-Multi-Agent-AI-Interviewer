# Fix script to clean up escaped characters in langgraph_flow.py

import re

# Read the file
with open('langgraph_flow.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace escaped newlines with actual newlines
content = content.replace(r'\r\n', '\n')

# Replace escaped quotes
content = content.replace(r'\"', '"')

# Write back
with open('langgraph_flow.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("File cleaned successfully!")
