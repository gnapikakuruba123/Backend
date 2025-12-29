# Smart LMS API Guide

## Automatic Learning Pipeline

The Smart LMS now features a **fully automatic learning pipeline** that processes uploaded PDFs and guides students through the complete learning journey.

## 🔄 Complete Workflow

### 1. Upload PDF (Automatic Pipeline Trigger)
```
POST /upload
```
**What happens automatically:**
- Extracts text from PDF
- Generates summary using Gemini AI
- Creates structured quiz questions
- Returns session ID for tracking

**Response includes:**
- `session_id`: Unique identifier for this learning session
- `summary`: AI-generated summary of the content
- `quiz`: Structured quiz with questions, options, and correct answers
- `instructions`: Next steps for the user

### 2. Ask Questions (Tutor Agent)
```
POST /chat
Body: {
  "session_id": "your-session-id",
  "question": "What is machine learning?"
}
```
- Chat with AI tutor about the uploaded content
- Get answers based on the generated summary

### 3. Submit Quiz Answers (Complete Analysis)
```
POST /submit-quiz
Body: {
  "session_id": "your-session-id",
  "answers": [
    {
      "question_id": "q1",
      "user_answer": "Option A",
      "time_taken": 25
    }
  ]
}
```

**What happens automatically:**
- Analyzes performance (Progress Agent)
- Identifies weak topics
- Generates personalized learning resources (Mentor Agent)
- Creates performance report

**Response includes:**
- Performance analysis with score and weak areas
- YouTube video links for weak topics
- Google article suggestions
- Study recommendations

## 📊 Key Features

### Automatic Summary Generation
- Uses Gemini AI to create concise summaries
- Stored for reuse throughout the session

### Intelligent Quiz Creation
- Generates MCQ and True/False questions
- Questions are mapped to specific topics
- Structured JSON format for easy processing

### Smart Progress Analysis
- Considers both correctness and time taken
- Identifies weak topics based on wrong/slow answers
- Provides performance levels and remarks

### Personalized Learning Resources
- YouTube search links for weak topics
- Google article suggestions
- Specific study tips and advice

## 🛠️ Additional Endpoints

### Session Management
```
GET /sessions - List all active sessions
GET /session/{session_id} - Get session details
```

### Individual Operations (Backward Compatibility)
```
POST /summary - Generate summary from raw text
POST /quiz-from-summary - Create quiz from summary
POST /progress - Analyze answers without context
POST /mentor - Get resources for specific topics
```

## 🚀 Quick Start

1. **Start the server:**
   ```bash
   python -m uvicorn main:app --reload
   ```

2. **Access Swagger UI:**
   ```
   http://127.0.0.1:8000/docs
   ```

3. **Upload a PDF:**
   - Use `/upload` endpoint
   - Get session_id, summary, and quiz

4. **Ask questions:**
   - Use `/chat` with session_id

5. **Submit quiz:**
   - Use `/submit-quiz` with answers
   - Get complete analysis and learning resources

## 📝 Example Flow

1. **Upload:** PDF → Summary + Quiz (automatic)
2. **Learn:** Ask questions using chat
3. **Test:** Answer quiz questions
4. **Improve:** Get personalized resources based on weak areas

## 🎯 Benefits

- **Zero Manual Steps:** Everything happens automatically after upload
- **Personalized Learning:** Resources tailored to individual weak areas
- **Complete Tracking:** Session-based progress monitoring
- **AI-Powered:** Uses Gemini API for intelligent content processing
- **RESTful Design:** Clean API structure for easy integration