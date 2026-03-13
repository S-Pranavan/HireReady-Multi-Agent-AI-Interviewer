# Add the new parsing method to interviewer.py

with open('agents/interviewer.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the _parse_grading_response method and add the new one after it
old_parse_method = '    def _parse_grading_response(self, response_text: str, topic: str) -> Tuple[int, str, list]:'

new_parse_method = '''    def _parse_enhanced_grading(self, response_text: str, topic: str) -> Tuple[int, str, str, Dict, list]:
        """Parse enhanced grading response with score  breakdown"""
        import re
        
        # Defaults
        accuracy = 2
        depth = 1
        relevance = 1
        total = 4
        feedback = "Unable to parse feedback."
        real_world_example = ""
        resources = []
        
        try:
            clean_text = response_text.replace("**", "")
            
            # Extract scores
            acc_match = re.search(r"ACCURACY:\\s*(\\d)", clean_text, re.IGNORECASE)
            if acc_match:
                accuracy = min(4, int(acc_match.group(1)))
            
            depth_match = re.search(r"DEPTH:\\s*(\\d)", clean_text, re.IGNORECASE)
            if depth_match:
                depth = min(3, int(depth_match.group(1)))
            
            rel_match = re.search(r"RELEVANCE:\\s*(\\d)", clean_text, re.IGNORECASE)
            if rel_match:
                relevance = min(3, int(rel_match.group(1)))
            
            total_match = re.search(r"TOTAL:\\s*(\\d+)", clean_text, re.IGNORECASE)
            if total_match:
                total = min(10, int(total_match.group(1)))
            else:
                total = accuracy + depth + relevance
            
            # Extract feedback
            feedback_match = re.search(r"FEEDBACK:\\s*(.*?)(?:REAL_WORLD_EXAMPLE:|RESOURCES:|$)", clean_text, re.IGNORECASE | re.DOTALL)
            if feedback_match:
                feedback = feedback_match.group(1).strip()
            
            # Extract real-world example
            example_match = re.search(r"REAL_WORLD_EXAMPLE:\\s*(.*?)(?:RESOURCES:|$)", clean_text, re.IGNORECASE | re.DOTALL)
            if example_match:
                real_world_example = example_match.group(1).strip()
            
            # Extract resources
            resources_match = re.search(r"RESOURCES:\\s*(.*)", clean_text, re.IGNORECASE | re.DOTALL)
            if resources_match:
                resource_text = resources_match.group(1).strip()
                if resource_text.lower() != "none":
                    resources = [r.strip() for r in resource_text.split(",")]
        
        except Exception as e:
            print(f"Error parsing enhanced grading: {e}")
        
        score_breakdown = {
            "accuracy": accuracy,
            "depth": depth,
            "relevance": relevance,
            "total": total
        }
        
        # Combine feedback with real-world example
        full_feedback = feedback
        if real_world_example:
            full_feedback += f"\\n\\n**Real-World Example**: {real_world_example}"
        
        return (total, full_feedback, real_world_example, score_breakdown, resources)
    
    def _parse_grading_response(self, response_text: str, topic: str) -> Tuple[int, str, list]:'''

# Add the new method before the old one
content = content.replace(old_parse_method, new_parse_method)

# Write back
with open('agents/interviewer.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("Added _parse_enhanced_grading() method!")
