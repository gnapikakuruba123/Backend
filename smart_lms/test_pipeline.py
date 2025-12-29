#!/usr/bin/env python3
"""
Test script to demonstrate the Smart LMS automatic pipeline
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def test_pipeline():
    print("🚀 Testing Smart LMS Automatic Pipeline")
    print("=" * 50)
    
    # Test 1: Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Server Status: {response.json()}")
    except:
        print("❌ Server not running. Please start with: python -m uvicorn main:app --reload")
        return
    
    # Test 2: Check sessions (should be empty initially)
    response = requests.get(f"{BASE_URL}/sessions")
    print(f"📋 Initial Sessions: {response.json()}")
    
    # Test 3: Simulate file upload with text content
    # Since we can't easily upload a real PDF in this test, we'll test other endpoints
    
    # Test 4: Test summary generation
    test_content = """
    Machine Learning is a subset of artificial intelligence that enables computers to learn and make decisions from data without being explicitly programmed. It involves algorithms that can identify patterns in data and make predictions or decisions based on those patterns. There are three main types of machine learning: supervised learning, unsupervised learning, and reinforcement learning. Supervised learning uses labeled data to train models, unsupervised learning finds patterns in unlabeled data, and reinforcement learning learns through interaction with an environment.
    """
    
    print("\n🧠 Testing Summary Generation...")
    response = requests.post(f"{BASE_URL}/summary", json=test_content)
    if response.status_code == 200:
        summary = response.json()["summary"]
        print(f"✅ Summary Generated: {summary[:100]}...")
        
        # Test 5: Test quiz generation from summary
        print("\n📝 Testing Quiz Generation...")
        response = requests.post(f"{BASE_URL}/quiz-from-summary", json=summary)
        if response.status_code == 200:
            quiz = response.json()["quiz"]
            print(f"✅ Quiz Generated with {len(quiz.get('questions', []))} questions")
            
            # Test 6: Test mentor suggestions
            print("\n🎯 Testing Mentor Suggestions...")
            weak_topics = ["Machine Learning Basics", "Supervised Learning"]
            response = requests.post(f"{BASE_URL}/mentor", json=weak_topics)
            if response.status_code == 200:
                suggestions = response.json()
                print(f"✅ Mentor Suggestions: {suggestions['message']}")
                print(f"📚 Resources for {len(suggestions['resources'])} topics")
    
    print("\n" + "=" * 50)
    print("🎉 Pipeline Test Complete!")
    print("\nTo test the full upload pipeline:")
    print("1. Start the server: python -m uvicorn main:app --reload")
    print("2. Go to http://127.0.0.1:8000/docs")
    print("3. Use the /upload endpoint to upload a PDF")
    print("4. Use the returned session_id for chat and quiz submission")

if __name__ == "__main__":
    test_pipeline()