# Add comprehensive debug logging to langgraph_flow.py

with open('langgraph_flow.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add logging at the start of interviewer_node
old_interviewer_start = '''    def _interviewer_node(self, state: GraphState) -> GraphState:
        """
        Interviewer node: Handles 3 phases:
        PHASE 1: Intake questions (3-5 questions, only if no CV)
        PHASE 2: Skill gap analysis after intake completion  
        PHASE 3: Technical questions (exactly 10, targeting skill gaps)
        """
        session = state["session"]
        user_input = state.get("user_input", "")'''

new_interviewer_start = '''    def _interviewer_node(self, state: GraphState) -> GraphState:
        """
        Interviewer node: Handles 3 phases:
        PHASE 1: Intake questions (3-5 questions, only if no CV)
        PHASE 2: Skill gap analysis after intake completion  
        PHASE 3: Technical questions (exactly 10, targeting skill gaps)
        """
        session = state["session"]
        user_input = state.get("user_input", "")
        
        print(f"\\n{'='*70}")
        print(f"🎤 INTERVIEWER NODE CALLED")
        print(f"   User input: {user_input[:50] if user_input else '(empty)'}...")
        print(f"   Total questions so far: {len(session.questions)}")
        print(f"   Intake count: {session.intake_questions_count}")
        print(f"   Intake complete: {session.intake_phase_complete}")
        print(f"{'='*70}")'''

content = content.replace(old_interviewer_start, new_interviewer_start)

# Add logging before question generation
old_gen_check = '''        # Generate next question
        should_generate = False
        question_type = "technical"  # Default
        
        # PHASE 1: Generate intake questions (if not complete)
        if not session.intake_phase_complete:
            if session.intake_questions_count < 5:  # Maximum 5 intake questions
                should_generate = True
                question_type = "intake"'''

new_gen_check = '''        # Generate next question
        should_generate = False
        question_type = "technical"  # Default
        
        print(f"\\n📝 Question Generation Check:")
        print(f"   Intake complete: {session.intake_phase_complete}")
        print(f"   Intake count: {session.intake_questions_count}")
        
        # PHASE 1: Generate intake questions (if not complete)
        if not session.intake_phase_complete:
            if session.intake_questions_count < 5:  # Maximum 5 intake questions
                should_generate = True
                question_type = "intake"
                print(f"   ✅ Will generate INTAKE question #{session.intake_questions_count}")'''

content = content.replace(old_gen_check, new_gen_check)

# Add logging after question generation
old_set_current = '''            state["current_question"] = session.questions[-1]["text"]
        
        state["session"] = session
        return state'''

new_set_current = '''            state["current_question"] = session.questions[-1]["text"]
            print(f"   ✅ Generated question: {state['current_question'][:60]}...")
        else:
            print(f"   ⚠️  No question generated (should_generate={should_generate})")
        
        print(f"   Final state - current_question: {state.get('current_question', '(empty)')[:60]}")
        print(f"{'='*70}\\n")
        
        state["session"] = session
        return state'''

content = content.replace(old_set_current, new_set_current)

with open('langgraph_flow.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("✅ Added comprehensive debug logging to LangGraph interviewer_node")
