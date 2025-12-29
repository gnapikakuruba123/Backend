#!/usr/bin/env python3
"""
Test script to debug chat endpoint
"""

import requests

def test_chat():
    # First, we need to create a session by uploading a file
    print("🔄 Creating a test session...")
    
    # Create test content
    import io
    test_content = b"""Machine Learning Basics

Machine learning is a method of data analysis that automates analytical model building. It is a branch of artificial intelligence based on the idea that systems can learn from data, identify patterns and make decisions with minimal human intervention.

Key concepts include supervised learning, unsupervised learning, and reinforcement learning."""
    
    test_file = io.BytesIO(test_content)
    files = {'file': ('ml_basics.txt', test_file, 'text/plain')}
    
    try:
        # Upload file to create session
        upload_response = requests.post('http://127.0.0.1:8000/upload', files=files, timeout=30)
        print(f"Upload Status: {upload_response.status_code}")
        
        if upload_response.status_code == 200:
            upload_result = upload_response.json()
            if 'error' in upload_result:
                print(f"❌ Upload Error: {upload_result['error']}")
                return
            
            session_id = upload_result.get('session_id')
            print(f"✅ Session created: {session_id}")
            
            # Now test the chat endpoint
            print("\n💬 Testing chat endpoint...")
            
            chat_data = {
                'session_id': session_id,
                'question': 'What is machine learning?'
            }
            
            chat_response = requests.post(
                'http://127.0.0.1:8000/chat',
                data=chat_data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                timeout=30
            )
            
            print(f"Chat Status: {chat_response.status_code}")
            
            if chat_response.status_code == 200:
                chat_result = chat_response.json()
                if 'error' in chat_result:
                    print(f"❌ Chat Error: {chat_result['error']}")
                else:
                    print("✅ Chat successful!")
                    print(f"Question: {chat_result.get('question')}")
                    print(f"Answer: {chat_result.get('answer', 'No answer')[:200]}...")
            else:
                print("❌ Chat failed!")
                try:
                    error_result = chat_response.json()
                    print(f"Error Response: {error_result}")
                except:
                    print(f"Response: {chat_response.text}")
        else:
            print("❌ Upload failed!")
            print(f"Response: {upload_response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_chat()