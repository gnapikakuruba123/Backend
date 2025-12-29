def analyze_progress(answers: dict, time_taken: dict, quiz_questions: list) -> dict:
    """
    Analyze student progress and identify weak topics
    """
    total = len(answers)
    correct = 0
    weak_questions = []
    weak_topics = []
    total_time = 0

    # Create a mapping of question IDs to topics
    question_topics = {}
    for question in quiz_questions:
        question_topics[question["id"]] = question["topic"]

    for q_id, data in answers.items():
        question_time = time_taken.get(q_id, 0)
        total_time += question_time
        
        if data["correct"]:
            correct += 1
        else:
            weak_questions.append(q_id)
            # Add topic to weak topics if answer is wrong
            if q_id in question_topics:
                topic = question_topics[q_id]
                if topic not in weak_topics:
                    weak_topics.append(topic)
        
        # Also consider slow answers as weak areas
        if question_time > 30:  # More than 30 seconds
            if q_id not in weak_questions:
                weak_questions.append(q_id)
            if q_id in question_topics:
                topic = question_topics[q_id]
                if topic not in weak_topics:
                    weak_topics.append(topic)

    score = int((correct / total) * 100) if total > 0 else 0
    avg_time_per_question = total_time / total if total > 0 else 0

    # Generate performance remarks
    if score >= 80:
        remarks = "Excellent performance! Keep up the good work."
    elif score >= 60:
        remarks = "Good job! Focus on weak areas for improvement."
    else:
        remarks = "Needs improvement. Please review the weak topics and practice more."

    # Add time-based remarks
    if avg_time_per_question > 45:
        remarks += " Consider practicing to improve your response time."
    elif avg_time_per_question < 10:
        remarks += " Great response time! Make sure to read questions carefully."

    return {
        "score_percentage": score,
        "correct_answers": correct,
        "total_questions": total,
        "weak_questions": weak_questions,
        "weak_topics": weak_topics,
        "total_time_seconds": total_time,
        "average_time_per_question": round(avg_time_per_question, 1),
        "remarks": remarks,
        "performance_level": "Excellent" if score >= 80 else "Good" if score >= 60 else "Needs Improvement"
    }
