#!/usr/bin/env python3
"""
Debug the upload endpoint step by step
"""

import os
from utils.pdf_reader import extract_text_from_pdf
from utils.image_reader import extract_text_from_image
from agents.tutor_agent import generate_summary
from agents.quiz_agent import generate_quiz

def test_components():
    print("🔍 Testing individual components...")
    
    # Test 1: Create a simple text file to simulate PDF content
    test_content = "This is a test document about machine learning. Machine learning is a subset of artificial intelligence."
    
    try:
        print("📝 Testing summary generation...")
        summary = generate_summary(test_content)
        print(f"✅ Summary: {summary[:100]}...")
        
        print("📋 Testing quiz generation...")
        quiz = generate_quiz(summary)
        print(f"✅ Quiz: {type(quiz)} with {len(quiz.get('questions', []))} questions")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in components: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_file_operations():
    print("📁 Testing file operations...")
    
    # Create a test file
    test_file_path = "data/uploads/test.txt"
    os.makedirs("data/uploads", exist_ok=True)
    
    try:
        with open(test_file_path, "w") as f:
            f.write("Test content for file operations")
        
        print(f"✅ File created: {test_file_path}")
        
        # Test reading
        with open(test_file_path, "r") as f:
            content = f.read()
        
        print(f"✅ File read: {content}")
        
        # Clean up
        os.remove(test_file_path)
        print("✅ File cleanup complete")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in file operations: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Starting component debugging...")
    
    if test_file_operations():
        print("✅ File operations working")
    else:
        print("❌ File operations failed")
        
    if test_components():
        print("✅ AI components working")
    else:
        print("❌ AI components failed")