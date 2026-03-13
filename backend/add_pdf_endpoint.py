# Add PDF download endpoint to main.py

pdf_endpoint = '''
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


'''

with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add the endpoint before the if __name__ == "__main__" block
insertion_point = 'if __name__ == "__main__":'
content = content.replace(insertion_point, pdf_endpoint + insertion_point)

# Also need to import datetime at the top if not already there
if 'from datetime import datetime' not in content:
    content = content.replace(
        'from fastapi import FastAPI',
        'from datetime import datetime\nfrom fastapi import FastAPI'
    )

with open('main.py', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("Added PDF download endpoint to main.py!")
