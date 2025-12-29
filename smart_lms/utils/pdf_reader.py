from pypdf import PdfReader
from PIL import Image, ImageEnhance, ImageFilter
import pytesseract
import fitz  # PyMuPDF
import io
import re
import logging
from collections import Counter
import numpy as np

def extract_text_from_pdf(file_path: str) -> str:
    """
    Enhanced PDF text extraction supporting all PDF types with quality validation:
    - Typed/selectable text PDFs: Normal text extraction
    - Handwritten/scanned PDFs: OCR processing with quality validation
    - Mixed PDFs: Page-by-page intelligent processing
    - Code-containing PDFs: Preserves formatting and indentation
    - Watermark detection: Filters out scanner watermarks and meaningless text
    """
    try:
        # First attempt: Try normal text extraction with pypdf
        text_content = _extract_with_pypdf(file_path)
        
        # If we got substantial text, check if it's meaningful
        if text_content and len(text_content.strip()) > 50:
            # Validate content quality
            quality_result = _validate_content_quality(text_content)
            if quality_result["is_valid"]:
                return _clean_and_format_text(text_content)
        
        # Fallback: Use PyMuPDF for better text extraction and OCR when needed
        return _extract_with_pymupdf(file_path)
        
    except Exception as e:
        logging.error(f"Error extracting text from PDF {file_path}: {str(e)}")
        # Final fallback: Try basic pypdf extraction
        try:
            basic_text = _extract_with_pypdf(file_path)
            quality_result = _validate_content_quality(basic_text)
            if quality_result["is_valid"]:
                return _clean_and_format_text(basic_text)
            else:
                return "The uploaded PDF appears to be image-based and could not be read clearly. Please upload a clearer scan or a text-based PDF."
        except:
            return "Error: Could not extract text from PDF. Please ensure the file is not corrupted."

def _extract_with_pypdf(file_path: str) -> str:
    """Basic text extraction using pypdf"""
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text() or ""
        text += page_text + "\n\n"
    return text

def _extract_with_pymupdf(file_path: str) -> str:
    """Advanced PDF processing with PyMuPDF and OCR fallback with quality validation"""
    doc = fitz.open(file_path)
    full_text = ""
    valid_pages = 0
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        
        # Try text extraction first
        page_text = page.get_text()
        
        # Validate page text quality
        quality_result = _validate_content_quality(page_text)
        
        if quality_result["is_valid"]:
            full_text += f"\n--- Page {page_num + 1} ---\n"
            full_text += _clean_and_format_text(page_text) + "\n\n"
            valid_pages += 1
        else:
            # This page likely contains images, handwriting, or scanned content
            # Apply enhanced OCR to this page
            ocr_text = _enhanced_ocr_pdf_page(page)
            ocr_quality = _validate_content_quality(ocr_text)
            
            if ocr_quality["is_valid"]:
                full_text += f"\n--- Page {page_num + 1} (OCR) ---\n"
                full_text += _clean_and_format_text(ocr_text) + "\n\n"
                valid_pages += 1
    
    doc.close()
    
    # Final validation of the complete extracted text
    if valid_pages == 0 or not full_text.strip():
        return "The uploaded PDF appears to be image-based and could not be read clearly. Please upload a clearer scan or a text-based PDF."
    
    final_quality = _validate_content_quality(full_text)
    if not final_quality["is_valid"]:
        return "The uploaded PDF appears to contain mostly watermarks or unreadable content. Please upload a document with clear educational content."
    
    return full_text

def _enhanced_ocr_pdf_page(page) -> str:
    """Apply enhanced OCR to a PDF page with improved preprocessing"""
    try:
        # Convert PDF page to image with higher resolution
        pix = page.get_pixmap(matrix=fitz.Matrix(3, 3))  # 3x zoom for better OCR
        img_data = pix.tobytes("png")
        
        # Convert to PIL Image
        image = Image.open(io.BytesIO(img_data))
        
        # First attempt: Standard OCR
        text = _apply_ocr_with_config(image)
        quality_result = _validate_content_quality(text)
        
        if quality_result["is_valid"]:
            return text
        
        # Second attempt: Enhanced preprocessing for poor quality scans
        enhanced_image = _preprocess_image_for_ocr(image)
        enhanced_text = _apply_ocr_with_config(enhanced_image)
        enhanced_quality = _validate_content_quality(enhanced_text)
        
        if enhanced_quality["is_valid"]:
            return enhanced_text
        
        # Third attempt: Different OCR configuration for handwritten content
        handwritten_text = _apply_handwritten_ocr(enhanced_image)
        handwritten_quality = _validate_content_quality(handwritten_text)
        
        if handwritten_quality["is_valid"]:
            return handwritten_text
        
        # Return the best attempt, even if not perfect
        return enhanced_text if len(enhanced_text.strip()) > len(text.strip()) else text
        
    except Exception as e:
        logging.error(f"Enhanced OCR failed for page: {str(e)}")
        return ""

def _preprocess_image_for_ocr(image):
    """Preprocess image to improve OCR accuracy"""
    try:
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(2.0)
        
        # Apply slight blur to reduce noise
        image = image.filter(ImageFilter.MedianFilter(size=3))
        
        # Convert to numpy array for thresholding
        img_array = np.array(image)
        
        # Apply adaptive thresholding
        threshold = np.mean(img_array) - 10
        img_array = np.where(img_array > threshold, 255, 0).astype(np.uint8)
        
        # Convert back to PIL Image
        processed_image = Image.fromarray(img_array)
        
        # Resize for better OCR (if image is too small)
        width, height = processed_image.size
        if width < 1000 or height < 1000:
            scale_factor = max(1000/width, 1000/height)
            new_width = int(width * scale_factor)
            new_height = int(height * scale_factor)
            processed_image = processed_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return processed_image
        
    except Exception as e:
        logging.error(f"Image preprocessing failed: {str(e)}")
        return image

def _apply_ocr_with_config(image):
    """Apply OCR with optimized configuration"""
    try:
        # Configuration for mixed content (text + numbers + symbols)
        config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,;:!?()[]{}+-*/=<>@#$%^&_|~`"\' \n\t'
        text = pytesseract.image_to_string(image, config=config)
        return text
    except:
        # Fallback to default OCR
        try:
            return pytesseract.image_to_string(image)
        except:
            return ""

def _apply_handwritten_ocr(image):
    """Apply OCR optimized for handwritten content"""
    try:
        # Configuration optimized for handwritten text
        config = r'--oem 3 --psm 8'  # Single word mode for better handwriting recognition
        text = pytesseract.image_to_string(image, config=config)
        return text
    except:
        return ""

def _validate_content_quality(text: str) -> dict:
    """
    Comprehensive content quality validation to detect meaningful educational content
    Returns: {"is_valid": bool, "reason": str, "confidence": float}
    """
    if not text or len(text.strip()) < 10:
        return {"is_valid": False, "reason": "Text too short", "confidence": 0.0}
    
    # Clean text for analysis
    clean_text = text.strip().lower()
    words = re.findall(r'\b\w+\b', clean_text)
    
    if len(words) < 5:
        return {"is_valid": False, "reason": "Too few words", "confidence": 0.0}
    
    # Define watermark and scanner-related terms
    watermark_terms = {
        'camscanner', 'cam', 'scanner', 'scan', 'adobe', 'acrobat', 'pdf', 'document',
        'page', 'created', 'with', 'app', 'mobile', 'phone', 'android', 'ios',
        'www', 'com', 'http', 'https', 'download', 'free', 'trial', 'version',
        'watermark', 'demo', 'sample', 'test', 'untitled', 'document1', 'doc'
    }
    
    # Count word frequencies
    word_counts = Counter(words)
    total_words = len(words)
    unique_words = len(word_counts)
    
    # Check for excessive repetition (watermark indicator)
    max_repetition = max(word_counts.values()) if word_counts else 0
    repetition_ratio = max_repetition / total_words if total_words > 0 else 0
    
    # Check for watermark dominance
    watermark_count = sum(count for word, count in word_counts.items() if word in watermark_terms)
    watermark_ratio = watermark_count / total_words if total_words > 0 else 0
    
    # Check for meaningful content indicators
    educational_terms = {
        'chapter', 'section', 'introduction', 'conclusion', 'analysis', 'theory',
        'concept', 'definition', 'example', 'problem', 'solution', 'method',
        'algorithm', 'function', 'class', 'variable', 'data', 'structure',
        'learning', 'study', 'research', 'experiment', 'result', 'discussion',
        'mathematics', 'science', 'engineering', 'computer', 'programming',
        'code', 'software', 'hardware', 'network', 'database', 'system'
    }
    
    educational_count = sum(count for word, count in word_counts.items() if word in educational_terms)
    educational_ratio = educational_count / total_words if total_words > 0 else 0
    
    # Check for sentence structure
    sentences = re.split(r'[.!?]+', clean_text)
    meaningful_sentences = [s for s in sentences if len(s.strip().split()) >= 4]
    sentence_ratio = len(meaningful_sentences) / len(sentences) if sentences else 0
    
    # Check for alphanumeric content ratio
    alphanumeric_chars = sum(1 for c in clean_text if c.isalnum())
    total_chars = len(re.sub(r'\s', '', clean_text))
    alphanumeric_ratio = alphanumeric_chars / total_chars if total_chars > 0 else 0
    
    # Scoring system
    confidence = 0.0
    reasons = []
    
    # Negative indicators
    if repetition_ratio > 0.3:  # More than 30% repetition
        confidence -= 0.4
        reasons.append(f"High repetition ratio: {repetition_ratio:.2f}")
    
    if watermark_ratio > 0.5:  # More than 50% watermark terms
        confidence -= 0.5
        reasons.append(f"High watermark ratio: {watermark_ratio:.2f}")
    
    if unique_words / total_words < 0.3:  # Less than 30% unique words
        confidence -= 0.3
        reasons.append(f"Low vocabulary diversity: {unique_words/total_words:.2f}")
    
    if alphanumeric_ratio < 0.6:  # Less than 60% meaningful characters
        confidence -= 0.2
        reasons.append(f"Low alphanumeric ratio: {alphanumeric_ratio:.2f}")
    
    # Positive indicators
    if educational_ratio > 0.05:  # At least 5% educational terms
        confidence += 0.3
        reasons.append(f"Educational content detected: {educational_ratio:.2f}")
    
    if sentence_ratio > 0.5:  # More than 50% meaningful sentences
        confidence += 0.2
        reasons.append(f"Good sentence structure: {sentence_ratio:.2f}")
    
    if unique_words > 20:  # Good vocabulary size
        confidence += 0.2
        reasons.append(f"Good vocabulary size: {unique_words}")
    
    # Check for code content (special case)
    code_indicators = ['def ', 'class ', 'import ', 'function', 'var ', 'let ', 'const ', '{', '}', ';']
    code_count = sum(1 for indicator in code_indicators if indicator in clean_text)
    if code_count >= 3:
        confidence += 0.3
        reasons.append("Code content detected")
    
    # Final decision
    is_valid = confidence > 0.0 and total_words >= 10
    
    # Special case: If text is very short but has educational terms, it might be valid
    if not is_valid and total_words >= 5 and educational_ratio > 0.2:
        is_valid = True
        confidence = 0.1
        reasons.append("Short but educational content")
    
    return {
        "is_valid": is_valid,
        "reason": "; ".join(reasons) if reasons else "No clear indicators",
        "confidence": max(0.0, min(1.0, confidence))
    }

def _clean_and_format_text(text: str) -> str:
    """Clean and format extracted text while preserving code structure and removing watermarks"""
    if not text:
        return ""
    
    # Remove common watermark patterns first
    watermark_patterns = [
        r'(?i)\b(camscanner|cam\s*scanner)\b',
        r'(?i)\b(created\s+with\s+camscanner)\b',
        r'(?i)\b(scanned\s+with\s+camscanner)\b',
        r'(?i)\b(adobe\s+scan)\b',
        r'(?i)\b(scan\s+with\s+adobe)\b',
        r'(?i)\b(www\.camscanner\.com)\b',
        r'(?i)\b(download\s+camscanner)\b',
        r'(?i)\b(free\s+scanner\s+app)\b',
        r'(?i)\b(mobile\s+scanner)\b',
        r'(?i)\b(document\s+scanner)\b',
        r'(?i)^\s*(page\s+\d+\s*of\s+\d+)\s*$',  # Page numbers
        r'(?i)^\s*(untitled\s*document)\s*$',     # Default document names
    ]
    
    # Apply watermark removal
    cleaned_text = text
    for pattern in watermark_patterns:
        cleaned_text = re.sub(pattern, '', cleaned_text)
    
    # Remove excessive whitespace created by watermark removal
    cleaned_text = re.sub(r'\n\s*\n\s*\n+', '\n\n', cleaned_text)
    
    # Preserve code blocks and indentation
    lines = cleaned_text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Skip lines that are likely watermarks or noise
        if _is_watermark_line(line):
            continue
            
        # Preserve lines that look like code (have significant indentation or code patterns)
        if _looks_like_code(line):
            cleaned_lines.append(line)  # Keep original formatting for code
        else:
            # Clean regular text lines
            cleaned_line = re.sub(r'\s+', ' ', line.strip())
            if cleaned_line and len(cleaned_line) > 2:  # Skip very short lines
                cleaned_lines.append(cleaned_line)
    
    # Join lines back together
    result = '\n'.join(cleaned_lines)
    
    # Remove excessive blank lines but preserve paragraph breaks
    result = re.sub(r'\n\s*\n\s*\n+', '\n\n', result)
    
    # Clean up common PDF extraction artifacts
    result = re.sub(r'[^\x00-\x7F]+', ' ', result)  # Remove non-ASCII characters
    result = re.sub(r'\s+', ' ', result)  # Normalize whitespace
    result = result.strip()
    
    return result

def _is_watermark_line(line: str) -> bool:
    """Check if a line is likely a watermark or noise"""
    if not line or len(line.strip()) < 3:
        return True
    
    line_lower = line.strip().lower()
    
    # Common watermark patterns
    watermark_indicators = [
        'camscanner', 'cam scanner', 'adobe scan', 'scanner app',
        'created with', 'scanned with', 'mobile scanner',
        'www.', '.com', 'download', 'free app',
        'page ', ' of ', 'untitled', 'document'
    ]
    
    # Check if line consists mainly of watermark terms
    words = line_lower.split()
    if len(words) <= 3:
        for indicator in watermark_indicators:
            if indicator in line_lower:
                return True
    
    # Check for repeated single words (common in watermarks)
    if len(words) >= 3 and len(set(words)) == 1:
        return True
    
    # Check for lines with only numbers and basic punctuation (page numbers, etc.)
    if re.match(r'^[\d\s\.\-\(\)\/]+$', line.strip()):
        return True
    
    return False

def validate_content_quality(text: str) -> dict:
    """
    Public interface for content quality validation
    """
    return _validate_content_quality(text)

def clean_and_format_text(text: str) -> str:
    """
    Public interface for text cleaning and formatting
    """
    return _clean_and_format_text(text)

def _looks_like_code(line: str) -> bool:
    """Detect if a line looks like programming code"""
    if not line.strip():
        return False
    
    # Code indicators
    code_patterns = [
        r'^\s*(def|class|import|from|if|else|elif|for|while|try|except|with)\s',  # Python keywords
        r'^\s*(function|var|let|const|if|else|for|while|class)\s',  # JavaScript keywords
        r'^\s*(public|private|protected|static|void|int|string|bool)\s',  # Java/C# keywords
        r'^\s*[a-zA-Z_][a-zA-Z0-9_]*\s*\([^)]*\)\s*[{:]',  # Function definitions
        r'^\s*[a-zA-Z_][a-zA-Z0-9_]*\s*=\s*[^=]',  # Variable assignments
        r'^\s*[{}]\s*$',  # Braces on their own lines
        r'^\s+[a-zA-Z_].*[;{}]\s*$',  # Indented lines ending with semicolon or braces
        r'^\s*//.*$|^\s*/\*.*\*/\s*$|^\s*#.*$',  # Comments
        r'^\s*<[^>]+>.*</[^>]+>\s*$',  # HTML/XML tags
    ]
    
    for pattern in code_patterns:
        if re.match(pattern, line):
            return True
    
    # Check for significant indentation (likely code)
    if len(line) - len(line.lstrip()) >= 4:  # 4+ spaces indentation
        return True
    
    return False
