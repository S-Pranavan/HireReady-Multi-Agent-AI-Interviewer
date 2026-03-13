# Fix start-interview to show proper question count for intake questions

with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the start-interview question building section
old_start = '''        # Build response
        question = Question(
            question_id=f"q_{result['session'].current_question_index}",
            question_text=current_q,
            difficulty="medium",
            current_question_number=result["session"].current_question_index + 1,
            total_questions=10
        )'''

new_start = '''        # Determine question type and count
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
            # Fallback
            q_num = 1
            total_q = 5 if not result["session"].intake_phase_complete else 10
        
        # Build response
        question = Question(
            question_id=f"q_{result['session'].current_question_index}",
            question_text=current_q,
            difficulty="medium",
            current_question_number=q_num,
            total_questions=total_q
        )'''

content = content.replace(old_start, new_start)

with open('main.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("✅ Fixed start-interview to show proper intake question count")
print("   Intake questions will now show: 'Question 1 of 5', 'Question 2 of 5', etc.")
