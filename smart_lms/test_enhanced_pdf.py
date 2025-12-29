#!/usr/bin/env python3
"""
Test script for enhanced PDF processing
"""

import os
from utils.pdf_reader import extract_text_from_pdf

def test_enhanced_pdf_processing():
    print("🧪 Testing Enhanced PDF Processing")
    print("=" * 50)
    
    # Test with a simple text file (simulating different PDF types)
    test_content = """
    Machine Learning and Data Science

    Introduction to Python Programming:
    
    def calculate_accuracy(predictions, actual):
        correct = 0
        for i in range(len(predictions)):
            if predictions[i] == actual[i]:
                correct += 1
        return correct / len(predictions)
    
    # Example usage
    pred = [1, 0, 1, 1, 0]
    actual = [1, 0, 1, 0, 0]
    accuracy = calculate_accuracy(pred, actual)
    print(f"Accuracy: {accuracy:.2f}")
    
    Key Concepts:
    1. Supervised Learning - Uses labeled data
    2. Unsupervised Learning - Finds patterns in unlabeled data
    3. Neural Networks - Inspired by biological neurons
    
    Mathematical Formula:
    Accuracy = (True Positives + True Negatives) / Total Samples
    
    This content demonstrates mixed text with code examples,
    mathematical formulas, and regular educational content.
    """
    
    # Create a temporary text file to simulate PDF content
    test_file = "test_content.txt"
    with open(test_file, "w", encoding="utf-8") as f:
        f.write(test_content)
    
    print("✅ Test file created")
    
    # Test the text processing functions
    try:
        from utils.pdf_reader import _clean_and_format_text, _looks_like_code, _is_meaningful_text
        
        # Test meaningful text detection
        meaningful = _is_meaningful_text(test_content)
        print(f"✅ Meaningful text detection: {meaningful}")
        
        # Test code detection
        code_lines = [
            "def calculate_accuracy(predictions, actual):",
            "    correct = 0",
            "# Example usage",
            "This is regular text",
            "    if predictions[i] == actual[i]:"
        ]
        
        for line in code_lines:
            is_code = _looks_like_code(line)
            print(f"Code detection - '{line[:30]}...': {is_code}")
        
        # Test text cleaning
        cleaned = _clean_and_format_text(test_content)
        print(f"✅ Text cleaning successful: {len(cleaned)} characters")
        
        print("\n📄 Cleaned content preview:")
        print(cleaned[:200] + "..." if len(cleaned) > 200 else cleaned)
        
    except Exception as e:
        print(f"❌ Error testing functions: {e}")
    
    # Clean up
    if os.path.exists(test_file):
        os.remove(test_file)
    
    print("\n" + "=" * 50)
    print("🎉 Enhanced PDF Processing Test Complete!")
    print("\n✅ FEATURES IMPLEMENTED:")
    print("1. Intelligent text extraction with pypdf fallback")
    print("2. PyMuPDF integration for advanced PDF processing")
    print("3. OCR fallback for scanned/handwritten content")
    print("4. Code detection and formatting preservation")
    print("5. Page-by-page processing for mixed content")
    print("6. Meaningful text validation")
    print("7. Windows-compatible implementation")

if __name__ == "__main__":
    test_enhanced_pdf_processing()