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
        
        return workflow.compile()\r\n    \r\n    def _skills_analysis_node(self, state: GraphState) -> GraphState:\r\n        \"\"\"\r\n        Skills Analysis Node: Perform skill gap analysis at the start.\r\n        Case A (CV): Extract skills and calculate gap.\r\n        Case B (No CV): Set flag to trigger intake phase.\r\n        \"\"\"\r\n        session = state[\"session\"]\r\n        \r\n        # Only run once (check if already done)\r\n        if session.skill_gap:  # Already analyzed\r\n            return state\r\n        \r\n        from utils.skill_gap_analyzer import (\r\n            get_job_requirements,\r\n            extract_skills_from_cv,\r\n            calculate_skill_gap\r\n        )\r\n        \r\n        # Get job requirements\r\n        requirements = get_job_requirements(\r\n            role=session.target_role.value,\r\n            level=session.experience_level.value\r\n        )\r\n        session.required_skills = requirements.get(\"required_skills\", [])\r\n        \r\n        # Case A: CV Uploaded\r\n        if session.cv_summary and len(session.cv_summary) > 100:\r\n            print(f\"  → Analyzing CV for skill gaps...\")\r\n            candidate_skills = extract_skills_from_cv(session.cv_summary)\r\n            gap = calculate_skill_gap(session.required_skills, candidate_skills)\r\n            \r\n            session.extracted_skills = candidate_skills\r\n            session.skill_gap = gap\r\n            session.intake_phase_complete = True  # Skip intake, go straight to technical\r\n            \r\n            print(f\"  → Found {len(candidate_skills)} skills in CV\")\r\n            print(f\"  → Skill gap: {gap['total_missing']} missing out of {gap['total_required']} required ({gap['gap_percentage']*100:.0f}% gap)\")\r\n        \r\n        # Case B: No CV - Will trigger intake phase\r\n        else:\r\n            print(f\"  → No CV provided. Intake phase will gather candidate background.\")\r\n            session.intake_phase_complete = False  # Will do 3-5 intake questions\r\n            session.extracted_skills = []\r\n            session.skill_gap = {\"missing\": session.required_skills, \"present\": [], \"gap_percentage\": 1.0}\r\n        \r\n        state[\"session\"] = session\r\n        return state
    
    def _planner_node(self, state: GraphState) -> GraphState:
        """
        Planner node: classify intent and update state.
        """
        session = state["session"]
        user_input = state.get("user_input", "")
        
        if not user_input:
            # First question - no classification needed
            session.set_intent(IntentType.ANSWER)
        else:
            # Classify intent
            intent, confidence = self.planner.classify_intent(user_input)
            session.set_intent(intent)
        
        state["session"] = session
        return state
    
    def _interviewer_node(self, state: GraphState) -> GraphState:
        """
        Interviewer node: generate questions and grade answers.
        """
        session = state["session"]
        user_input = state.get("user_input", "")
        
        # If there's an answer to grade
        if user_input and session.questions:
            current_q = session.questions[-1] # Always get the last added question
            
            if session.is_gathering_info:
                # Gathering phase: Don't grade, just accumulate info
                session.cv_summary += f"\n\n[Candidate Input]: {user_input}"
                session.gathering_turn_count += 1
                
                # feedback
                feedback = "Thank you. Let's proceed."
                grade = 0
                session.add_answer(user_input, grade, feedback)
                state["current_feedback"] = feedback
                state["learning_content"] = None  # No learning in gathering phase
                
                # Check if we should switch to technical
                if session.gathering_turn_count >= 2: # Completed Intro + 1 follow up
                    session.is_gathering_info = False
                    # Next question will be technical
            else:
                # Technical phase: Grade normally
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
        # Condition: 
        # 1. If gathering, continue until limit.
        # 2. If technical, continue until MAX questions (accounting for gathering ones if needed, or just total count)
        
        # We start counting technical questions from when is_gathering_info becomes False
        # But for simplicity, we'll just check if we are complete
        
        should_generate = False
        if session.is_gathering_info:
            should_generate = True
        elif session.current_question_index < MAX_QUESTIONS + session.gathering_turn_count: 
            # Allow MAX_QUESTIONS *technical* questions
            should_generate = True
            
        if should_generate:
            if session.is_gathering_info:
                if session.questions: # If we already asked the first intro
                     next_topic = "intro_gathering_followup"
                else: 
                     next_topic = "intro_gathering" # First question
            else:
                # Determine next technical topic
                topics_covered = [q.get("topic", "") for q in session.questions if q.get("topic") not in ["intro_gathering", "intro_gathering_followup"]]
                next_topic = self.interviewer.suggest_next_topic(
                    role=session.target_role,
                    scores=session.scores,
                    topics_covered=topics_covered
                )
            
            # Generate question
            question_text = self.interviewer.generate_question(
                role=session.target_role,
                experience_level=session.experience_level,
                topic=next_topic,
                difficulty="medium",
                cv_context=session.cv_summary
            )
            
            # Add question to session
            session.add_question({
                "id": f"q_{len(session.questions)}",
                "text": question_text,
                "topic": next_topic,
                "difficulty": "medium"
            })
            
            state["current_question"] = question_text
        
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
        
        if intent == IntentType.FINISH or session.is_complete():
            return "report"
        elif intent == IntentType.DOUBT:
            return "specialist"
        else:  # ANSWER
            return "interviewer"
    
    def _check_interview_complete(self, state: GraphState) -> str:
        """
        Check if interview should continue or generate report.
        """
        session = state["session"]
        
        # Check completion
        # If gathering, never complete (agent logic handles transition)
        if session.is_gathering_info:
             return "end" # Continue to next turn (which will be gathering)
             
        # If technical, check limit
        # We allow MAX_QUESTIONS technical questions + gathering questions
        # session.current_question_index is total questions asked
        # session.gathering_turn_count is number of gathering questions
        technical_questions_count = session.current_question_index - session.gathering_turn_count
        
        if technical_questions_count >= MAX_QUESTIONS:
            return "report"
        elif session.is_complete(): # catch-all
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
