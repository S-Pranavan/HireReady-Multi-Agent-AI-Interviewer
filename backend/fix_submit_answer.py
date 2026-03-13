# Fix submit-answer endpoint to properly handle intake and technical questions

with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the next question building logic in submit-answer
old_logic = '''        # Build next question
        next_question = Question(
            question_id=f"q_{result['session'].current_question_index}",
            question_text=result["current_question"],
            difficulty="medium",
            current_question_number=result["session"].current_question_index + 1,
            total_questions=10
        )'''

new_logic = '''        # Get the next question
        current_q = result.get("current_question", "")
        
        # If no question in result, get from session's questions list
        if not current_q and result["session"].questions:
            current_q = result["session"].questions[-1]["text"]
        
        # Determine question type and count
        if result["session"].questions:
            last_q = result["session"].questions[-1]
            q_type = last_q.get("type", "technical")
            
            if q_type == "intake":
                # Intake question
                q_num = result["session"].intake_questions_count
                total_q = 5  # Max intake questions
            else:
                # Technical question
                tech_count = sum(1 for q in result["session"].questions if q.get("type") == "technical")
                q_num = tech_count
                total_q = 10
        else:
            q_num = 1
            total_q = 10
        
        # Build next question
        next_question = Question(
            question_id=f"q_{result['session'].current_question_index}",
            question_text=current_q,
            difficulty="medium",
            current_question_number=q_num,
            total_questions=total_q
        )'''

content = content.replace(old_logic, new_logic)

with open('main.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("✅ Fixed submit-answer to properly show intake vs technical questions")
print("   - Intake questions: Show as 'Question X of 5'")
print("   - Technical questions: Show as 'Question X of 10'")
