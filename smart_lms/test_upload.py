#!/usr/bin/env python3
"""
Test script to debug file upload issue
"""

import requests
import io

def test_upload():
    # Create a simple test text file (not PDF)
    test_content = b"""Machine Learning and Artificial Intelligence

Machine learning is a subset of artificial intelligence (AI) that enables computers to learn and make decisions from data without being explicitly programmed. It involves algorithms that can identify patterns in data and make predictions or decisions based on those patterns.

Types of Machine Learning:
1. Supervised Learning: Uses labeled data to train models
2. Unsupervised Learning: Finds patterns in unlabeled data  
3. Reinforcement Learning: Learns through interaction with an environment

Applications:
- Image recognition
- Natural language processing
- Recommendation systems
- Autonomous vehicles
- Medical diagnosis

Machine learning has revolutionized many industries and continues to be a rapidly growing field with enormous potential for future innovations."""
    
    test_file = io.BytesIO(test_content)
    
    # Test with a .txt file instead of .pdf
    files = {'file': ('machine_learning.txt', test_file, 'text/plain')}
    
    try:
        response = requests.post('http://127.0.0.1:8000/upload', files=files)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            if 'error' in result:
                print(f"❌ Backend Error: {result['error']}")
            else:
                print("✅ Upload successful!")
                print(f"Session ID: {result.get('session_id')}")
                print(f"Summary: {result.get('summary', 'No summary')[:100]}...")
                print(f"Quiz Questions: {len(result.get('quiz', {}).get('questions', []))}")
        else:
            print("❌ Upload failed!")
            try:
                error_result = response.json()
                print(f"Error Response: {error_result}")
            except:
                print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_upload()