from utils.gemini_client import generate
import json
import re

def generate_quiz(summary: str) -> dict:
    word_count = len(summary.split())

    if word_count < 300:
        count = "8"
    else:
        count = "12"

    prompt = f"""
    Generate exactly {count} quiz questions based on the summary in JSON format.
    
    Return ONLY a valid JSON object with this exact structure:
    {{
        "questions": [
            {{
                "id": "q1",
                "type": "mcq",
                "question": "Question text here?",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_answer": "Option A",
                "topic": "Main topic this question covers"
            }},
            {{
                "id": "q2", 
                "type": "true_false",
                "question": "True or false question?",
                "options": ["True", "False"],
                "correct_answer": "True",
                "topic": "Topic name"
            }}
        ]
    }}

    Mix question types: MCQ and True/False.
    Make questions clear and educational.
    Ensure topics are specific subject areas from the content.

    Summary:
    {summary}
    """
    
    try:
        response = generate(prompt)
        # Try to extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            quiz_data = json.loads(json_match.group())
            return quiz_data
        else:
            # Fallback if JSON parsing fails
            return create_fallback_quiz(summary)
    except:
        return create_fallback_quiz(summary)

def create_fallback_quiz(summary: str) -> dict:
    """Create a simple fallback quiz if JSON parsing fails"""
    return {
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "question": "What is the main topic of this content?",
                "options": ["Topic A", "Topic B", "Topic C", "Topic D"],
                "correct_answer": "Topic A",
                "topic": "General Understanding"
            },
            {
                "id": "q2",
                "type": "true_false", 
                "question": "This content contains educational material.",
                "options": ["True", "False"],
                "correct_answer": "True",
                "topic": "Content Analysis"
            }
        ]
    }
