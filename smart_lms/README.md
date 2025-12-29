# Smart LMS - Web Application

A complete Learning Management System with **web interface** powered by FastAPI and Google's Gemini AI.

## 🌟 Features

- **📁 File Upload**: Drag & drop PDF/Image files
- **🤖 AI Summary**: Automatic content summarization using Gemini AI
- **💬 Interactive Chat**: Ask questions about uploaded content
- **📝 Smart Quizzes**: Auto-generated MCQ and True/False questions
- **📊 Progress Analysis**: Performance tracking with weak area identification
- **📚 Personalized Resources**: YouTube videos and articles for improvement

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure API Key
Add your Gemini API key to `.env`:
```
GEMINI_API_KEY=your_actual_api_key_here
```

### 3. Run the Application

**Option 1: Quick Demo (Recommended)**
```bash
python demo.py
```
This will start the server and automatically open your browser.

**Option 2: Manual Start**
```bash
python -m uvicorn main:app --reload
```
Then visit: `http://127.0.0.1:8000`

## 🖥️ Web Interface

The application now features a **complete web interface** instead of Swagger UI:

- **Modern Design**: Clean, responsive interface
- **Drag & Drop**: Easy file uploading
- **Real-time Updates**: Live status updates and responses
- **Interactive Elements**: Chat, quiz, and results all in one page
- **Mobile Friendly**: Works on desktop and mobile devices

## 🔄 User Journey

1. **📤 Upload**: Drag & drop a PDF or image file
2. **📝 Summary**: AI automatically generates content summary
3. **💭 Questions**: Ask the AI tutor about the content
4. **🎯 Quiz**: Answer auto-generated questions
5. **📈 Results**: Get performance analysis and learning resources

## 🛠️ For Developers

### API Endpoints (Backend)
- `GET /` - Web interface (main page)
- `POST /upload` - File upload and processing
- `POST /chat` - Q&A with AI tutor
- `POST /submit-quiz` - Quiz submission and analysis
- `GET /health` - API health check

### Admin Access
- `GET /admin/docs` - API documentation (for development)

### Architecture
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript
- **Backend**: FastAPI with Jinja2 templates
- **AI**: Google Gemini API for content processing
- **Storage**: In-memory session management

## 📱 Demo Instructions

1. **Start the application**: `python demo.py`
2. **Upload a PDF**: Use the drag & drop area or click "Choose File"
3. **Review Summary**: AI-generated summary appears automatically
4. **Ask Questions**: Use the chat section to interact with AI tutor
5. **Take Quiz**: Answer the auto-generated questions
6. **View Results**: Get your score and personalized learning resources

## 🎓 Perfect for Faculty Evaluation

- **Professional Interface**: Looks like a real web application
- **No Technical Complexity**: Simple point-and-click operation
- **Complete Workflow**: Demonstrates full AI-powered learning pipeline
- **Responsive Design**: Works on any device or screen size
- **Clean Code**: Well-structured and documented for academic review

## 🔧 Technical Details

- **No Swagger UI**: Clean interface without technical API documentation
- **Session Management**: Tracks user progress across the learning journey
- **Error Handling**: User-friendly error messages and status updates
- **Performance**: Optimized for smooth user experience
- **Security**: API endpoints properly secured and validated

## 📊 Multi-Agent System

- **Tutor Agent**: Content summarization and Q&A
- **Quiz Agent**: Intelligent question generation
- **Progress Agent**: Performance analysis and weak area detection
- **Mentor Agent**: Personalized resource recommendations

---

**Ready to demo?** Just run `python demo.py` and show off your Smart LMS! 🎉