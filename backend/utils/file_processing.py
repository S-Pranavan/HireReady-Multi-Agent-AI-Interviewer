import io
import os
from typing import Optional
import PyPDF2
import docx
import google.generativeai as genai
from config import GEMINI_API_KEY

def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file content."""
    try:
        pdf_file = io.BytesIO(file_content)
        reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return ""

def extract_text_from_docx(file_content: bytes) -> str:
    """Extract text from DOCX file content."""
    try:
        docx_file = io.BytesIO(file_content)
        doc = docx.Document(docx_file)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        return text
    except Exception as e:
        print(f"Error extracting DOCX: {e}")
        return ""

def extract_text_from_image(file_content: bytes, mime_type: str) -> str:
    """Extract text from Image file content using Gemini Vision."""
    if not GEMINI_API_KEY:
        print("GEMINI_API_KEY not found, cannot process image")
        return ""
        
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        image_parts = [
            {
                "mime_type": mime_type,
                "data": file_content
            }
        ]
        
        prompt = "Extract all text from this resume/CV image. partial text is okay. return only the text."
        response = model.generate_content([prompt, image_parts[0]])
        return response.text
    except Exception as e:
        print(f"Error extracting Image: {e}")
        return ""

def extract_text_from_file(file_content: bytes, filename: str, content_type: str) -> str:
    """Dispatcher function to extract text based on file type."""
    filename_lower = filename.lower()
    
    if filename_lower.endswith('.pdf'):
        return extract_text_from_pdf(file_content)
    elif filename_lower.endswith('.docx') or filename_lower.endswith('.doc'):
        return extract_text_from_docx(file_content)
    elif content_type.startswith('image/') or filename_lower.endswith(('.png', '.jpg', '.jpeg')):
        return extract_text_from_image(file_content, content_type)
    else:
        # Try decoding as plain text
        try:
            return file_content.decode('utf-8')
        except:
            return ""
