"""
LangGraph orchestration for multi-agent interview flow.
Implements the Check-Act-Loop pattern with Planner -> Interviewer/Specialist -> Report.
"""
from typing import Dict, Any, TypedDict, Annotated, Optional
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from state import InterviewState
from agents import PlannerAgent, InterviewerAgent, SpecialistAgent, ReportGenerator
from schemas import IntentType
from config import MAX_QUESTIONS

# Force reload for updated InterviewerAgent fallback logic


class GraphState(TypedDict):
    """Type definition for graph state"""
    session: InterviewState
    user_input: str
    current_question: str
    current_feedback: str
    should_continue: bool
    report: Dict
    learning_content: Optional[Dict]  # Educational content for low scores



class InterviewOrchestrator:
    """
    Orchestrates the multi-agent interview workflow using LangGraph.
    """
    
    def __init__(self):
        """Initialize agents and build graph"""
        self.planner = PlannerAgent()
        self.interviewer = InterviewerAgent()
        self.specialist = SpecialistAgent()
        self.report_gen = ReportGenerator()
        
        # Build the workflow graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow.
        
        Flow:
        START -> planner_node -> [interviewer_node | specialist_node | report_node] -> END
        """
        workflow = StateGraph(GraphState)
        
        # Add nodes
        workflow.add_node("skills_analysis", self._skills_analysis_node)  # NEW: Skill gap analysis
        workflow.add_node("planner", self._planner_node)
        workflow.add_node("interviewer", self._interviewer_node)
        workflow.add_node("specialist", self._specialist_node)
        workflow.add_node("report", self._report_node)
        
        # Set entry point
        workflow.set_entry_point("skills_analysis")  # Start with skills analysis
        
        # Add edge from skills_analysis to planner
        workflow.add_edge("skills_analysis", "planner")
        
        # Add conditional edges from planner
        workflow.add_conditional_edges(
            "planner",
            self._route_after_planner,
            {
                "interviewer": "interviewer",
                "specialist": "specialist",
                "report": "report",
                "end": END
            }
        )
        
        # After interviewer, check if interview complete
        workflow.add_conditional_edges(
            "interviewer",
            self._check_interview_complete,
            {
                "continue": "planner",
                "report": "report",
                "end": END
            }
        )
        
        # After specialist, end (wait for next user input)
        workflow.add_edge("specialist", END)
        
        # After report, end
        workflow.add_edge("report", END)
        
        return workflow.compile()
    
    def _skills_analysis_node(self, state: GraphState) -> GraphState:
        """
        Skills Analysis Node: Perform skill gap analysis at the start.
        Case A (CV): Extract skills and calculate gap.
        Case B (No CV): Set flag to trigger intake phase.
        """
        session = state["session"]
        
        # Only run once (check if already done)
        if session.skill_gap:  # Already analyzed
            return state
        
        from utils.skill_gap_analyzer import (
            get_job_requirements,
            extract_skills_from_cv,
            calculate_skill_gap
        )
        
        # Get job requirements
        requirements = get_job_requirements(
            role=session.target_role.value,
            level=session.experience_level.value
        )
        session.required_skills = requirements.get("required_skills", [])
        
        # Case A: CV Uploaded
        if session.cv_summary and len(session.cv_summary) > 100:
            print(f"  → Analyzing CV for skill gaps...")
            candidate_skills = extract_skills_from_cv(session.cv_summary)
            gap = calculate_skill_gap(session.required_skills, candidate_skills)
            
            session.extracted_skills = candidate_skills
            session.skill_gap = gap
            session.intake_phase_complete = True  # Skip intake, go straight to technical
            
            print(f"  → Found {len(candidate_skills)} skills in CV")
            print(f"  → Skill gap: {gap['total_missing']} missing out of {gap['total_required']} required ({gap['gap_percentage']*100:.0f}% gap)")
        
        # Case B: No CV - Will trigger intake phase
        else:
            print(f"  → No CV provided. Intake phase will gather candidate background.")
            session.intake_phase_complete = False  # Will do 3-5 intake questions
            session.extracted_skills = []
            session.skill_gap = {"missing": session.required_skills, "present": [], "gap_percentage": 1.0}
        
        state["session"] = session
        return state
    
    def _planner_node(self, state: GraphState) -> GraphState:
        """
        Planner node: classify intent and update state.
        """
        session = state["session"]
        user_input = state.get("user_input", "")
        
        print(f"\n📋 PLANNER NODE CALLED")
        print(f"   User input: {user_input[:50] if user_input else '(none)'}")
        
        if not user_input:
            # First question - no classification needed
            session.set_intent(IntentType.ANSWER)
            print(f"   Intent set to: ANSWER (no input)")
        else:
            # Classify intent
            intent, confidence = self.planner.classify_intent(user_input)
            session.set_intent(intent)
            print(f"   Intent classified as: {intent} (confidence: {confidence})")
        
        state["session"] = session
        return state
    
    def _interviewer_node(self, state: GraphState) -> GraphState:
        """
        Interviewer node: Handles 3 phases:
        PHASE 1: Intake questions (3-5 questions, only if no CV)
        PHASE 2: Skill gap analysis after intake completion  
        PHASE 3: Technical questions (exactly 10, targeting skill gaps)
        """
        session = state["session"]
        user_input = state.get("user_input", "")
        
        print(f"\n{'='*70}")
        print(f"🎤 INTERVIEWER NODE CALLED")
        print(f"   User input: {user_input[:50] if user_input else '(empty)'}...")
        print(f"   Total questions so far: {len(session.questions)}")
        print(f"   Intake count: {session.intake_questions_count}")
        print(f"   Intake complete: {session.intake_phase_complete}")
        print(f"{'='*70}")
        
        # If there's an answer to grade from previous question
        if user_input and session.questions:
            current_q = session.questions[-1]
            question_type = current_q.get("type", "technical")
            
           # PHASE 1: Intake Phase - Don't grade, just collect info
            if not session.intake_phase_complete and question_type == "intake":
                # Store intake response
                session.cv_summary += f"\n\n[Q{session.intake_questions_count}]: {current_q['text']}"
                session.cv_summary += f"\n[A]: {user_input}"
                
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
                grade, feedback, score_breakdown, resources, needs_learning = self.interviewer.grade_answer(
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
        
        print(f"\n📝 Question Generation Check:")
        print(f"   Intake complete: {session.intake_phase_complete}")
        print(f"   Intake count: {session.intake_questions_count}")
        
        # PHASE 1: Generate intake questions (if not complete)
        if not session.intake_phase_complete:
            if session.intake_questions_count < 5:  # Maximum 5 intake questions
                should_generate = True
                question_type = "intake"
                print(f"   ✅ Will generate INTAKE question #{session.intake_questions_count}")
        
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
            print(f"   ✅ Generated question: {state['current_question'][:60]}...")
        else:
            print(f"   ⚠️  No question generated (should_generate={should_generate})")
        
        print(f"   Final state - current_question: {state.get('current_question', '(empty)')[:60]}")
        print(f"{'='*70}\n")
        
        state["session"] = session
        return state
    
    def _specialist_node(self, state: GraphState) -> GraphState:
        """
        Specialist node: provide explanations via RAG.
        """
        session = state["session"]
        user_input = state.get("user_input", "")
        
        # Get current topic from last question
        if session.questions:
            last_q = session.questions[-1]
            topic = last_q.get("topic", "general concept")
        else:
            topic = "general concept"
        
        # Query RAG for explanation
        explanation_data = self.specialist.explain_concept(
            query=user_input,
            topic=topic,
            role=session.target_role.value
        )
        
        # Format for user
        explanation = self.specialist.format_explanation_for_user(explanation_data)
        
        state["current_feedback"] = explanation
        state["session"] = session
        
        return state
    
    def _report_node(self, state: GraphState) -> GraphState:
        """
        Report node: generate final job-readiness report.
        """
        session = state["session"]
        
        # Generate report
        report = self.report_gen.generate_report(
            candidate_id=session.candidate_id,
            target_role=session.target_role.value,
            experience_level=session.experience_level.value,
            questions=session.questions,
            answers=session.answers,
            scores=session.scores,
            feedbacks=session.feedbacks
        )
        
        # Mark session as completed
        session.status = "completed"
        
        state["report"] = report.model_dump()
        state["session"] = session
        state["should_continue"] = False
        
        return state
    
    def _route_after_planner(self, state: GraphState) -> str:
        """
        Decide which node to route to after planner.
        """
        session = state["session"]
        intent = session.current_intent
        
        print(f"\n🔀 ROUTING AFTER PLANNER:")
        print(f"   Intent: {intent}")
        print(f"   is_complete(): {session.is_complete()}")
        print(f"   intake_phase_complete: {session.intake_phase_complete}")
        print(f"   questions count: {len(session.questions)}")
        print(f"   answers count: {len(session.answers)}")
        
        if intent == IntentType.FINISH or session.is_complete():
            print(f"   → Routing to: REPORT")
            return "report"
        elif intent == IntentType.DOUBT:
            print(f"   → Routing to: SPECIALIST")
            return "specialist"
        else:  # ANSWER
            print(f"   → Routing to: INTERVIEWER")
            return "interviewer"
    
    def _check_interview_complete(self, state: GraphState) -> str:
        """
        Check if interview should continue or generate report.
        """
        session = state["session"]
        
        # Check completion
        # Count technical questions only
        technical_questions_count = sum(1 for q in session.questions if q.get("type") == "technical")
        
        if technical_questions_count >= MAX_QUESTIONS:
            return "report"
        elif session.is_complete():
            return "report"
        else:
            return "end"
    
    def run_step(self, graph_state: GraphState) -> GraphState:
        """
        Execute one step of the interview graph.
        Returns updated state with question, feedback, and optionally learning content.
        """
        # Initialize learning_content if not present
        if "learning_content" not in graph_state:
            graph_state["learning_content"] = None
        
        # Increase recursion limit to handle long conversations + gathering phase
        config = {"recursion_limit": 100}
        result = self.graph.invoke(graph_state, config=config)
        return result


# Global orchestrator instance
_orchestrator = None

def get_orchestrator() -> InterviewOrchestrator:
    """Get or create global orchestrator"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = InterviewOrchestrator()
    return _orchestrator
