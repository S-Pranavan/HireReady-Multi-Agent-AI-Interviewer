# Add debug logging and fix question numbering

with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add debug logging in submit-answer after getting the next question
debug_section = '''        # Determine question type and count
        if result["session"].questions:
            last_q = result["session"].questions[-1]
            q_type = last_q.get("type", "technical")
            
            if q_type == "intake":
                # Intake question - show as "Question X of 5"
                q_num = result["session"].intake_questions_count
                total_q = 5
            else:
                # Technical question - show as "Question X of 10"
                tech_count = sum(1 for q in result["session"].questions if q.get("type") == "technical")
                q_num = tech_count
                total_q = 10
        else:
            q_num = 1
            total_q = 10'''

debug_section_new = '''        # Determine question type and count
        if result["session"].questions:
            last_q = result["session"].questions[-1]
            q_type = last_q.get("type", "technical")
            
            # Debug logging
            print(f"🔍 DEBUG submit-answer:")
            print(f"   Total questions in session: {len(result['session'].questions)}")
            print(f"   Last question type: {q_type}")
            print(f"   Intake count: {result['session'].intake_questions_count}")
            print(f"   Intake complete: {result['session'].intake_phase_complete}")
            
            if q_type == "intake":
                # Intake question - use the count which was ALREADY incremented
                # intake_questions_count is incremented AFTER adding question
                # So if we just added intake_1, count is already 2
                q_num = result["session"].intake_questions_count
                total_q = 5
                print(f"   → Showing as intake Q{q_num} of {total_q}")
            else:
                # Technical question - count technical questions
                tech_count = sum(1 for q in result["session"].questions if q.get("type") == "technical")
                q_num = tech_count
                total_q = 10
                print(f"   → Showing as technical Q{q_num} of {total_q}")
        else:
            q_num = 1
            total_q = 10'''

content = content.replace(debug_section, debug_section_new)

with open('main.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("✅ Added debug logging to submit-answer")
print("   This will help us see what's happening with question counts")
