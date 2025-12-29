import urllib.parse

def suggest_resources(weak_topics: list) -> dict:
    """
    Generate learning resources for weak topics
    """
    if not weak_topics:
        return {
            "message": "Great job! No weak areas identified.",
            "resources": []
        }

    resources = []

    for topic in weak_topics:
        # URL encode the topic for proper search links
        encoded_topic = urllib.parse.quote_plus(f"{topic} tutorial explanation")
        youtube_query = urllib.parse.quote_plus(f"{topic} explained")
        
        resources.append({
            "topic": topic,
            "youtube_link": f"https://www.youtube.com/results?search_query={youtube_query}",
            "google_articles": f"https://www.google.com/search?q={encoded_topic}",
            "study_tips": f"Focus on understanding the core concepts of {topic}. Practice with examples and take notes."
        })

    return {
        "message": f"Found {len(weak_topics)} areas for improvement. Here are personalized learning resources:",
        "weak_topics_count": len(weak_topics),
        "resources": resources,
        "general_advice": "Review these topics, watch the suggested videos, and practice regularly. Don't hesitate to ask questions!"
    }
