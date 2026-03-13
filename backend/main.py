"""
FastAPI Main Application - HireReady Job Readiness Assessment System.
"""
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Optional, Annotated
import uuid
from datetime import datetime

# Local imports
from schemas import (
    CVUploadRequest, CVUploadResponse,
    StartInterviewRequest, QuestionResponse,
    AnswerSubmissionRequest, AnswerResponse,
    JobReadinessReport, Question, AnswerFeedback,
    JobRole, ExperienceLevel
)
from pii_redactor import redact_pii, count_pii_instances
from state import InterviewState
from langgraph_flow import get_orchestrator, GraphState
from config import DEBUG, HOST, PORT
from utils.file_processing import extract_text_from_file

# Initialize FastAPI app
app = FastAPI(
    title="HireReady API",
    description="Multi-agent LLM-powered job-readiness assessment system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store (for MVP - use Redis/DB in production)
sessions: Dict[str, InterviewState] = {}


@app.on_event("startup")
async def startup_event():
    """Initialize knowledge base on startup"""
    print("\n" + "=" * 60)
    print(" Loading RAG Knowledge Base...")
    print("=" * 60)
    
    try:
        from rag.chroma_client import get_chroma_client
        import os
        
        client = get_chroma_client()
        
        # Check if already loaded
        count = client.collection.count()
        if count > 0:
            print(f"✓ Knowledge base loaded ({count} entries)")
        else:
            # Load knowledge from JSON files
            knowledge_dir = os.path.join(os.path.dirname(__file__), "knowledge")
            if os.path.exists(knowledge_dir):
                client.load_all_knowledge(knowledge_dir)
                print("✓ Knowledge base initialized")
            else:
                print("⚠ Knowledge directory not found - learning mode will use fallback")
    except Exception as e:
        print(f"⚠ Failed to load knowledge base: {e}")
        print("  Learning mode will use fallback")
    
    print("=" * 60 + "\n")



@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "HireReady API",
        "status": "active",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/upload-cv", response_model=CVUploadResponse)
async def upload_cv(
    target_role: Annotated[JobRole, Form()],
    cv_file: UploadFile = File(None),
    cv_text: Annotated[Optional[str], Form()] = None,
    experience_level: Annotated[Optional[ExperienceLevel], Form()] = ExperienceLevel.JUNIOR,
    no_cv: Annotated[bool, Form()] = False
):
    """
    Upload CV and create candidate profile.
    Accepts PDF, DOCX, Image, or plain text.
    If no_cv is True, initializes interview with gathering phase.
    """
    try:
        final_cv_text = ""
        is_gathering_info = False

        if no_cv:
            is_gathering_info = True
            final_cv_text = "No CV provided. Candidate will provide background during interview."
        elif cv_file:
            content = await cv_file.read()
            final_cv_text = extract_text_from_file(content, cv_file.filename, cv_file.content_type)
            if not final_cv_text.strip():
                 raise HTTPException(status_code=400, detail="Could not extract text from file.")
        elif cv_text:
            final_cv_text = cv_text
        else:
            raise HTTPException(status_code=400, detail="Either CV file, text, or 'no_cv' flag must be provided.")

        # Redact PII from CV (if present and not just placeholder)
        has_pii = False
        pii_count = {}
        
        if not is_gathering_info:
            clean_cv = redact_pii(final_cv_text)
            pii_count = count_pii_instances(final_cv_text)
            has_pii = any(count > 0 for count in pii_count.values())
            final_cv_text = clean_cv
        
        # Generate unique IDs
        candidate_id = f"candidate_{uuid.uuid4().hex[:12]}"
        session_token = f"session_{uuid.uuid4().hex[:16]}"
        
        # Create interview state
        session = InterviewState(
            session_id=session_token,
            candidate_id=candidate_id,
            target_role=target_role,
            experience_level=experience_level or "junior",
            is_gathering_info=is_gathering_info
        )
        session.cv_summary = final_cv_text[:2000]  # Store first 2000 chars as summary/context
        
        # Store session
        sessions[session_token] = session
        
        msg = "CV uploaded successfully."
        if is_gathering_info:
            msg = "Profile created. Ready to gather background information."
        elif has_pii:
            msg += " PII has been redacted."

        return CVUploadResponse(
            candidate_id=candidate_id,
            session_token=session_token,
            message=msg,
            pii_detected=has_pii,
            pii_count=pii_count
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing CV: {str(e)}")


@app.post("/api/start-interview", response_model=QuestionResponse)
async def start_interview(request: StartInterviewRequest):
    """
    Start the interview process.
    Returns the first question.
    """
    try:
        # Get session (could be from upload or existing)
        session_token = request.candidate_id  # Using candidate_id as token for simplicity
        
        # Check if session exists, otherwise create new one
        if session_token not in sessions:
            session = InterviewState(
                session_id=session_token,
                candidate_id=request.candidate_id,
                target_role=request.target_role,
                experience_level=request.experience_level or "junior"
            )
            sessions[session_token] = session
        
        session = sessions[session_token]
        
        # Initialize graph state
        graph_state: GraphState = {
            "session": session,
            "user_input": "",
            "current_question": "",
            "current_feedback": "",
            "should_continue": True,
            "report": {}
        }
        
        # Run orchestrator to get first question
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
        
        # Determine question type and count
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
        )
        
        return QuestionResponse(
            question=question,
            session_token=session_token,
            progress_percentage=(result["session"].current_question_index / 10) * 100
        )
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error starting interview: {str(e)}")


@app.post("/api/answer", response_model=AnswerResponse)
async def submit_answer(request: AnswerSubmissionRequest):
    """
    Submit an answer to the current question.
    Returns feedback and next question or completion status.
    """
    try:
        # Get session
        session_token = request.session_token
        print(f"\n{'='*70}")
        print(f"📥 SUBMIT ANSWER CALLED")
        print(f"   Session Token: {session_token}")
        print(f"   Answer: {request.answer_text[:50] if request.answer_text else '(empty)'}...")
        print(f"{'='*70}")
        
        if session_token not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions[session_token]
        print(f"   Session found - Questions: {len(session.questions)}, Intake count: {session.intake_questions_count}")
        
        # Redact PII from answer
        clean_answer = redact_pii(request.answer_text)
        
        # Update graph state with user answer
        graph_state: GraphState = {
            "session": session,
            "user_input": clean_answer,
            "current_question": "",
            "current_feedback": "",
            "should_continue": True,
            "report": {}
        }
        
        # Run orchestrator
        print(f"   Running orchestrator...")
        orchestrator = get_orchestrator()
        result = orchestrator.run_step(graph_state)
        print(f"   Orchestrator completed")
        print(f"   Result current_question: {result.get('current_question', '(empty)')[:50] if result.get('current_question') else '(empty)'}")
        
        # Update stored session
        sessions[session_token] = result["session"]
        
        # Check if interview is complete
        if result.get("report"):
            # Interview complete - return report
            return AnswerResponse(
                feedback=AnswerFeedback(
                    grade=result["session"].scores[-1] if result["session"].scores else 0,
                    feedback=result["current_feedback"],
                    is_correct=result["session"].scores[-1] >= 3 if result["session"].scores else False
                ),
                next_question=None,
                interview_completed=True
            )
        
        # Get the next question
        current_q = result.get("current_question", "")
        
        # If no question in result, get from session's questions list
        if not current_q and result["session"].questions:
            current_q = result["session"].questions[-1]["text"]
            print(f"   ⚠️ Fallback: Using last question from session questions list")
        
        # CRITICAL: Force generate if still no question during intake/technical phases
        if not current_q:
            print(f"   ❌ ERROR: No current question found! Force generating...")
            session = result["session"]
            
            if not session.intake_phase_complete and session.intake_questions_count < 5:
                # Generate next intake question
                from agents import InterviewerAgent
                interviewer = InterviewerAgent()
                current_q = interviewer.generate_intake_question(
                    role=session.target_role,
                    experience_level=session.experience_level,
                    question_number=session.intake_questions_count
                )
                session.add_question({
                    "id": f"intake_{session.intake_questions_count}",
                    "text": current_q,
                    "type": "intake",
                    "topic": "background_gathering"
                })
                session.intake_questions_count += 1
                sessions[session_token] = session
                result["session"] = session
                print(f"   🔄 Force-generated intake question #{session.intake_questions_count}")
            elif session.intake_phase_complete:
                # Generate technical question
                from agents import InterviewerAgent
                from utils.skill_gap_analyzer import prioritize_gap_topics
                interviewer = InterviewerAgent()
                
                gap_topics = prioritize_gap_topics(session.skill_gap, session.target_role.value)
                tech_count = sum(1 for q in session.questions if q.get("type") == "technical")
                next_topic = gap_topics[tech_count % len(gap_topics)] if gap_topics else "general programming"
                
                current_q = interviewer.generate_question(
                    role=session.target_role,
                    experience_level=session.experience_level,
                    topic=next_topic,
                    difficulty="medium",
                    cv_context=session.cv_summary,
                    skill_gap_context=session.skill_gap
                )
                session.add_question({
                    "id": f"tech_{tech_count}",
                    "text": current_q,
                    "topic": next_topic,
                    "type": "technical",
                    "difficulty": "medium"
                })
                sessions[session_token] = session
                result["session"] = session
                print(f"   🔄 Force-generated technical question #{tech_count + 1}")
        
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
        )
        
        # Debug logging
        print(f"\n{'='*70}")
        print(f"📤 RETURNING NEXT QUESTION TO FRONTEND:")
        print(f"   Question ID: {next_question.question_id}")
        print(f"   Question Number: {q_num} of {total_q}")
        print(f"   Question Type: {q_type if result['session'].questions else 'unknown'}")
        print(f"   Question Text: {current_q[:80]}...")
        print(f"   Total Questions in Session: {len(result['session'].questions)}")
        print(f"   Intake Count: {result['session'].intake_questions_count}")
        print(f"   Intake Complete: {result['session'].intake_phase_complete}")
        print(f"{'='*70}\n")
        
        # Build feedback from last answer
        last_grade = result["session"].scores[-1] if result["session"].scores else 3
        feedback = AnswerFeedback(
            grade=last_grade,
            feedback=result["current_feedback"],
            is_correct=last_grade >= 3
        )
        
        return AnswerResponse(
            feedback=feedback,
            next_question=next_question,
            interview_completed=False,
            learning_content=result.get("learning_content")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_msg = f"ERROR in submit_answer: {type(e).__name__}: {str(e)}"
        print(error_msg)
        traceback.print_exc()
        
        # Write to log file for debugging
        with open("last_error.log", "w") as f:
            f.write(error_msg + "\n")
            traceback.print_exc(file=f)
            
        raise HTTPException(status_code=500, detail=f"Error processing answer: {str(e)}")


@app.get("/api/report/{session_token}", response_model=JobReadinessReport)
async def get_report(session_token: str):
    """
    Get the final job-readiness report for a completed interview.
    """
    try:
        # Get session
        if session_token not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions[session_token]
        
        # Check if interview is complete
        if session.status != "completed":
            raise HTTPException(status_code=400, detail="Interview not yet completed")
        
        # Generate report
        from agents.report import ReportGenerator
        report_gen = ReportGenerator()
        
        report = report_gen.generate_report(
            candidate_id=session.candidate_id,
            target_role=session.target_role.value,
            experience_level=session.experience_level.value,
            questions=session.questions,
            answers=session.answers,
            scores=session.scores,
            feedbacks=session.feedbacks
        )
        
        return report
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")


@app.get("/api/session/{session_token}")
async def get_session_status(session_token: str):
    """
    Get current session status and progress.
    """
    try:
        if session_token not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions[session_token]
        
        return {
            "session_id": session.session_id,
            "candidate_id": session.candidate_id,
            "status": session.status,
            "current_question_index": session.current_question_index,
            "total_questions": len(session.questions),
            "average_score": session.get_average_score(),
            "created_at": session.created_at.isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching session: {str(e)}")



@app.get("/api/download-report/{session_token}")
async def download_pdf_report(session_token: str):
    """
    Generate and download PDF report for completed interview.
    """
    import os
    from fastapi.responses import FileResponse
    from utils.pdf_generator import generate_interview_pdf
    
    try:
        if session_token not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions[session_token]
        
        # Check if interview is complete
        if session.status != "completed":
            raise HTTPException(status_code=400, detail="Interview not yet completed")
        
        # Prepare session data for PDF
        session_data = {
            'target_role': session.target_role.value,
            'experience_level': session.experience_level.value,
            'questions': session.questions,
            'answers': session.answers,
            'scores': session.scores,
            'feedbacks': session.feedbacks,
            'score_breakdowns': getattr(session, 'score_breakdowns', []),
            'learning_resources': []
        }
        
        # Add learning resources
        for i, q in enumerate(session.questions):
            if i < len(session.scores) and session.scores[i] < 8:
                topic = q.get('topic', 'General')
                try:
                    specialist = SpecialistAgent(chroma_client=chroma_client)
                    resources = specialist.get_topic_resources(topic, session.target_role.value)
                    session_data['learning_resources'].append({
                        'topic': topic,
                        'resources': resources
                    })
                except:
                    pass
        
        # Generate PDF
        pdf_filename = f"HireReady_Report_{session.candidate_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf_path = os.path.join("reports", pdf_filename)
        
        # Create reports directory if it doesn't exist
        os.makedirs("reports", exist_ok=True)
        
        generate_interview_pdf(session_data, pdf_path)
        
        return FileResponse(
            path=pdf_path,
            filename=pdf_filename,
            media_type='application/pdf',
            headers={
                "Content-Disposition": f"attachment; filename={pdf_filename}"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error generating PDF: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error generating PDF: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    print(f"🚀 Starting HireReady API server on {HOST}:{PORT}")
    print(f"📝 API Documentation: http://{HOST}:{PORT}/docs")
    uvicorn.run("main:app", host=HOST, port=PORT, reload=DEBUG)
