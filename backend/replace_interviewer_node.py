# Script to replace the _interviewer_node method in langgraph_flow.py

# Read the file
with open('langgraph_flow.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find start and end of _interviewer_node method
start_idx = None
end_idx = None

for i, line in enumerate(lines):
    if 'def _interviewer_node(self, state: GraphState)' in line:
        start_idx = i
    elif start_idx is not None and line.startswith('    def ') and i > start_idx:
        end_idx = i
        break

if start_idx is None:
    print("ERROR: Could not find _interviewer_node method")
    exit(1)

if end_idx is None:
    # Method goes to end of file or class
    end_idx = len(lines)

print(f"Found _interviewer_node at lines {start_idx+1} to {end_idx}")

# New method content
new_method_lines = '''    def _interviewer_node(self, state: GraphState) -> GraphState:
        """
        Interviewer node: Handles 3 phases:
        PHASE 1: Intake questions (3-5 questions, only if no CV)
        PHASE 2: Skill gap analysis after intake completion  
        PHASE 3: Technical questions (exactly 10, targeting skill gaps)
        """
        session = state["session"]
        user_input = state.get("user_input", "")
        
        # If there's an answer to grade from previous question
        if user_input and session.questions:
            current_q = session.questions[-1]
            question_type = current_q.get("type", "technical")
            
           # PHASE 1: Intake Phase - Don't grade, just collect info
            if not session.intake_phase_complete and question_type == "intake":
                # Store intake response
                session.cv_summary += f"\\n\\n[Q{session.intake_questions_count}]: {current_q['text']}"
                session.cv_summary += f"\\n[A]: {user_input}"
                
                feedback = "Thank you for sharing. Let's continue."
                grade = 0  # Intake questions aren't graded
                session.add_answer(user_input, grade, feedback)
                state["current_feedback"] = feedback
                state["learning_content"] = None
                
                # Check if intake is complete (minimum 3 questions)
                if session.intake_questions_count >= 3:
                    print(f"  → Intake phase complete. Analyzing responses for skill gap...")
                    
                    # Perform skill gap analysis from intake responses
                    from utils.skill_gap_analyzer import extract_skills_from_intake, calculate_skill_gap
                    
                    candidate_skills = extract_skills_from_intake(session.answers)
                    gap = calculate_skill_gap(session.required_skills, candidate_skills)
                    
                    session.extracted_skills = candidate_skills
                    session.skill_gap = gap
                    session.intake_phase_complete = True
                    
                    print(f"  → Detected {len(candidate_skills)} skills from intake")
                    print(f"  → Skill gap: {gap['total_missing']}/{gap['total_required']} skills missing ({gap['gap_percentage']*100:.0f}%)")
            
            # PHASE 3: Technical Phase - Grade with scoring
            elif session.intake_phase_complete and question_type == "technical":
                grade, feedback, resources, needs_learning = self.interviewer.grade_answer(
                    question=current_q["text"],
                    candidate_answer=user_input,
                    topic=current_q.get("topic", "")
                )
                session.add_answer(user_input, grade, feedback)
                state["current_feedback"] = feedback
                
                # Generate learning content if score is low  
                if needs_learning:
                    print(f"  → Generating learning content for topic: {current_q.get('topic', 'unknown')}")
                    learning_content = self.specialist.generate_learning_content(
                        topic=current_q.get("topic", "general concepts"),
                        question=current_q["text"],
                        role=session.target_role.value,
                        user_answer=user_input
                    )
                    state["learning_content"] = learning_content
                else:
                    state["learning_content"] = None
        
        # Generate next question
        should_generate = False
        question_type = "technical"  # Default
        
        # PHASE 1: Generate intake questions (if not complete)
        if not session.intake_phase_complete:
            if session.intake_questions_count < 5:  # Maximum 5 intake questions
                should_generate = True
                question_type = "intake"
        
        # PHASE 3: Generate technical questions (if intake complete)
        elif session.intake_phase_complete:
            # Count only technical questions
            technical_q_count = sum(1 for q in session.questions if q.get("type") == "technical")
            if technical_q_count < MAX_QUESTIONS:
                should_generate = True
                question_type = "technical"
        
        if should_generate:
            if question_type == "intake":
                # Generate intake question
                question_text = self.interviewer.generate_intake_question(
                    role=session.target_role,
                    experience_level=session.experience_level,
                    question_number=session.intake_questions_count
                )
                
                session.add_question({
                    "id": f"intake_{session.intake_questions_count}",
                    "text": question_text,
                    "type": "intake",
                    "topic": "background_gathering"
                })
                session.intake_questions_count += 1
                
            else:  # technical question
                # Use skill gap to determine next topic
                from utils.skill_gap_analyzer import prioritize_gap_topics
                
                gap_topics = prioritize_gap_topics(session.skill_gap, session.target_role.value)
                
                # Get next topic from gap (cycle through if needed)
                technical_q_count = sum(1 for q in session.questions if q.get("type") == "technical")
                next_topic = gap_topics[technical_q_count % len(gap_topics)] if gap_topics else "general programming"
                
                # Generate question targeting the gap
                question_text = self.interviewer.generate_question(
                    role=session.target_role,
                    experience_level=session.experience_level,
                    topic=next_topic,
                    difficulty="medium",
                    cv_context=session.cv_summary,
                    skill_gap_context=session.skill_gap
                )
                
                session.add_question({
                    "id": f"tech_{technical_q_count}",
                    "text": question_text,
                    "topic": next_topic,
                    "type": "technical",
                    "difficulty": "medium"
                })
            
            state["current_question"] = session.questions[-1]["text"]
        
        state["session"] = session
        return state
    
'''.splitlines(keepends=True)

# Replace the method
new_lines = lines[:start_idx] + new_method_lines + lines[end_idx:]

# Write back
with open('langgraph_flow.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.writelines(new_lines)

print("_interviewer_node method replaced successfully!")

