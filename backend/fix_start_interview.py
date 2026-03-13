# Quick fix script for start-interview endpoint

with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the start-interview function
old_section = '''        # Run orchestrator to get first question
        orchestrator = get_orchestrator()
        result = orchestrator.run_step(graph_state)
        
        # Update stored session
        sessions[session_token] = result["session"]
        
        # Build response
        question = Question(
            question_id=f"q_{result['session'].current_question_index}",
            question_text=result["current_question"],
            difficulty="medium",
            current_question_number=result["session"].current_question_index + 1,
            total_questions=10
        )'''

new_section = '''        # Run orchestrator to get first question
        orchestrator = get_orchestrator()
        result = orchestrator.run_step(graph_state)
        
        # Update stored session
        sessions[session_token] = result["session"]
        
        # Get the current question
        current_q = result.get("current_question", "")
        
        # If no question in result, get from session's questions list
        if not current_q and result["session"].questions:
            current_q = result["session"].questions[-1]["text"]
        
        # Fallback if still no question - force generate intake
        if not current_q:
            print(f"⚠️ No question generated. Generating intake question...")
            from agents import InterviewerAgent
            interviewer = InterviewerAgent()
            current_q = interviewer.generate_intake_question(
                role=result['session'].target_role,
                experience_level=result['session'].experience_level,
                question_number=0
            )
            # Add to session
            result["session"].add_question({
                "id": "intake_0",
                "text": current_q,
                "type": "intake",
                "topic": "background_gathering"
            })
            result["session"].intake_questions_count = 1
            sessions[session_token] = result["session"]
        
        # Build response
        question = Question(
            question_id=f"q_{result['session'].current_question_index}",
            question_text=current_q,
            difficulty="medium",
            current_question_number=result["session"].current_question_index + 1,
            total_questions=10
        )'''

content = content.replace(old_section, new_section)

# Also add traceback to exception
content = content.replace(
    '    except Exception as e:\n        raise HTTPException(status_code=500, detail=f"Error starting interview: {str(e)}")',
    '    except Exception as e:\n        import traceback\n        traceback.print_exc()\n        raise HTTPException(status_code=500, detail=f"Error starting interview: {str(e)}")'
)

with open('main.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("✅ Fixed start-interview endpoint to properly generate questions for no-CV flow")
