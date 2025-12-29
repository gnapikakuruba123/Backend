from fastapi import FastAPI, UploadFile, File, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import shutil
import os
import uuid
from typing import Dict, List

from utils.pdf_reader import extract_text_from_pdf
from utils.image_reader import extract_text_from_image
from utils.report_generator import generate_report

from agents.tutor_agent import generate_summary, tutor_chat
from agents.quiz_agent import generate_quiz
from agents.progress_agent import analyze_progress
from agents.mentor_agent import suggest_resources

# Disable Swagger UI for production
app = FastAPI(
    title="Smart LMS Backend (Gemini Powered)",
    docs_url=None,  # Disable /docs
    redoc_url=None  # Disable /redoc
)

# Setup templates
templates = Jinja2Templates(directory="templates")

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# In-memory storage for summaries and sessions
summaries_storage: Dict[str, str] = {}
sessions_storage: Dict[str, dict] = {}

# Pydantic models for request/response
class QuizAnswer(BaseModel):
    question_id: str
    user_answer: str
    time_taken: int  # in seconds

class QuizSubmission(BaseModel):
    session_id: str
    answers: List[QuizAnswer]

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the main web interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload PDF and automatically generate summary + quiz
    Returns: session_id, summary, quiz, and instructions
    """
    try:
        # Save uploaded file
        file_path = f"{UPLOAD_DIR}/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract text from file
        content = ""
        try:
            if file.filename.lower().endswith(".pdf"):
                content = extract_text_from_pdf(file_path)
            elif file.filename.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".bmp")):
                content = extract_text_from_image(file_path)
            elif file.filename.lower().endswith((".txt", ".md")):
                # Handle text files with quality validation
                with open(file_path, "r", encoding="utf-8") as f:
                    raw_content = f.read()
                
                # Import validation function from pdf_reader
                from utils.pdf_reader import validate_content_quality, clean_and_format_text
                
                # Validate content quality
                quality_result = validate_content_quality(raw_content)
                if not quality_result["is_valid"]:
                    return {"error": f"The uploaded file appears to contain mostly watermarks or meaningless content. Please upload a document with clear educational content. Reason: {quality_result['reason']}"}
                
                # Clean and format the content
                content = clean_and_format_text(raw_content)
            else:
                return {"error": "Unsupported file format. Please upload PDF, image, or text files."}
        except Exception as e:
            # If file processing fails, return error
            return {"error": f"Failed to process file: {str(e)}"}

        # Check if content was extracted
        if not content or len(content.strip()) < 10:
            return {"error": "No readable content found in the file. Please upload a valid PDF or image with text."}

        # Generate unique session ID
        session_id = str(uuid.uuid4())

        # Step 1: Generate summary automatically
        try:
            summary = generate_summary(content)
        except Exception as e:
            return {"error": f"Failed to generate summary: {str(e)}"}
        
        # Step 2: Store summary for reuse
        summaries_storage[session_id] = summary

        # Step 3: Generate quiz automatically
        try:
            quiz_data = generate_quiz(summary)
        except Exception as e:
            return {"error": f"Failed to generate quiz: {str(e)}"}

        # Store session data
        sessions_storage[session_id] = {
            "filename": file.filename,
            "summary": summary,
            "quiz": quiz_data,
            "content": content
        }

        return {
            "session_id": session_id,
            "summary": summary,
            "quiz": quiz_data,
            "instructions": {
                "next_steps": [
                    "1. Review the generated summary",
                    "2. Use the /chat endpoint to ask questions about the content",
                    "3. Answer the quiz questions",
                    "4. Submit your answers using /submit-quiz endpoint",
                    "5. Get personalized learning resources based on your performance"
                ],
                "chat_endpoint": f"POST /chat with session_id: {session_id}",
                "quiz_submission": f"POST /submit-quiz with session_id: {session_id}"
            }
        }
    
    except Exception as e:
        # General error handling
        return {"error": f"Upload failed: {str(e)}"}

@app.post("/summary")
def get_summary(content: str):
    """Generate summary from raw content"""
    return {"summary": generate_summary(content)}

@app.post("/chat")
def chat(session_id: str = Form(...), question: str = Form(...)):
    """
    Chat with tutor about the uploaded content using session ID
    """
    try:
        print(f"Chat request - Session ID: {session_id}, Question: {question[:50]}...")
        
        if session_id not in summaries_storage:
            print(f"Session not found: {session_id}")
            return {"error": "Session not found. Please upload a file first."}
        
        summary = summaries_storage[session_id]
        print(f"Found summary for session {session_id}: {len(summary)} characters")
        
        if not summary or len(summary.strip()) < 10:
            return {"error": "No content available for this session. Please upload a file first."}
        
        try:
            answer = tutor_chat(summary, question)
            print(f"Generated answer: {len(answer)} characters")
            
            if not answer or len(answer.strip()) < 5:
                answer = "I apologize, but I couldn't generate a proper response to your question. This might be due to API limitations or the content not containing relevant information. Please try rephrasing your question or upload a different document."
            
            return {
                "session_id": session_id,
                "question": question,
                "answer": answer
            }
        except Exception as e:
            print(f"Error generating answer: {str(e)}")
            return {"error": f"Failed to generate response: {str(e)}"}
            
    except Exception as e:
        print(f"Chat endpoint error: {str(e)}")
        return {"error": f"Chat service error: {str(e)}"}

@app.post("/quiz")
def quiz(summary: str):
    return {"quiz": generate_quiz(summary)}

@app.post("/submit-quiz")
def submit_quiz(submission: QuizSubmission):
    """
    Submit quiz answers and get complete analysis with learning resources
    """
    session_id = submission.session_id
    
    if session_id not in sessions_storage:
        return {"error": "Session not found. Please upload a file first."}
    
    session_data = sessions_storage[session_id]
    quiz_questions = session_data["quiz"]["questions"]
    
    # Process answers and time taken
    answers = {}
    time_taken = {}
    
    for answer in submission.answers:
        q_id = answer.question_id
        user_answer = answer.user_answer
        time_taken[q_id] = answer.time_taken
        
        # Find correct answer for this question
        correct_answer = None
        for question in quiz_questions:
            if question["id"] == q_id:
                correct_answer = question["correct_answer"]
                break
        
        answers[q_id] = {
            "user_answer": user_answer,
            "correct_answer": correct_answer,
            "correct": user_answer == correct_answer
        }
    
    # Step 1: Analyze progress
    progress_result = analyze_progress(answers, time_taken, quiz_questions)
    
    # Step 2: Generate mentor suggestions based on weak topics
    mentor_suggestions = suggest_resources(progress_result["weak_topics"])
    
    # Step 3: Generate report
    report_data = {
        **progress_result,
        "session_id": session_id,
        "mentor_suggestions": mentor_suggestions
    }
    generate_report(report_data)
    
    # Return complete analysis
    return {
        "session_id": session_id,
        "progress_analysis": progress_result,
        "learning_resources": mentor_suggestions,
        "next_steps": [
            "Review your weak topics using the provided resources",
            "Watch the suggested YouTube videos",
            "Read the recommended articles", 
            "Practice more questions on weak areas",
            "Feel free to ask questions using the /chat endpoint"
        ]
    }

# Additional endpoints for individual operations (backward compatibility)
@app.post("/quiz-from-summary") 
def quiz_from_summary(summary: str):
    """Generate quiz from summary"""
    return {"quiz": generate_quiz(summary)}

@app.post("/progress")
def progress_analysis(answers: dict, time_taken: dict):
    """Analyze progress without quiz questions context"""
    # Create dummy quiz questions for backward compatibility
    dummy_questions = [{"id": q_id, "topic": "General"} for q_id in answers.keys()]
    result = analyze_progress(answers, time_taken, dummy_questions)
    generate_report(result)
    return result

@app.post("/mentor")
def mentor_resources(weak_topics: list):
    """Get mentor suggestions for specific topics"""
    return suggest_resources(weak_topics)

@app.get("/session/{session_id}")
def get_session_info(session_id: str):
    """Get information about a specific session"""
    if session_id not in sessions_storage:
        return {"error": "Session not found"}
    
    session_data = sessions_storage[session_id]
    return {
        "session_id": session_id,
        "filename": session_data["filename"],
        "has_summary": bool(session_data.get("summary")),
        "has_quiz": bool(session_data.get("quiz")),
        "quiz_questions_count": len(session_data.get("quiz", {}).get("questions", []))
    }

@app.get("/sessions")
def list_sessions():
    """List all active sessions"""
    sessions = []
    for session_id, data in sessions_storage.items():
        sessions.append({
            "session_id": session_id,
            "filename": data["filename"],
            "quiz_questions": len(data.get("quiz", {}).get("questions", []))
        })
    return {"sessions": sessions, "total": len(sessions)}

# Health check endpoint
@app.get("/health")
def health_check():
    """API health check"""
    return {"status": "ok", "message": "Smart LMS API is running"}

# Admin access to docs (for development/debugging)
@app.get("/admin/docs")
def admin_docs():
    """Redirect to API documentation for admin use"""
    from fastapi.openapi.docs import get_swagger_ui_html
    return get_swagger_ui_html(openapi_url="/openapi.json", title="Smart LMS API Docs")

@app.get("/openapi.json")
def get_openapi():
    """Get OpenAPI schema for admin docs"""
    from fastapi.openapi.utils import get_openapi
    return get_openapi(
        title="Smart LMS API",
        version="1.0.0",
        description="Smart Learning Management System API",
        routes=app.routes,
    )