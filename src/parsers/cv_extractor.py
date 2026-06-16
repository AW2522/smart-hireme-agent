import os
import tempfile
import fitz  # PyMuPDF
import docx

def extract_cv_text(uploaded_file) -> str:
    """
    Saves a Streamlit uploaded file temporarily to disk,
    detects whether it is PDF or DOCX, extracts text,
    and cleans up the file.
    """
    filename = uploaded_file.name
    ext = os.path.splitext(filename)[1].lower()

    if ext not in [".pdf", ".docx"]:
        raise ValueError(f"Unsupported file format '{ext}'. Only PDF and DOCX files are allowed.")

    # Create temporary file to save uploaded content
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as temp_file:
            temp_file.write(uploaded_file.read())
            temp_path = temp_file.name

        text = ""
        if ext == ".pdf":
            doc = fitz.open(temp_path)
            for page in doc:
                text += page.get_text()
            doc.close()
        elif ext == ".docx":
            doc = docx.Document(temp_path)
            paragraphs = [p.text for p in doc.paragraphs]
            text = "\n".join(paragraphs)

        print(f"Extracted {len(text)} characters from {filename}")
        return text

    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception as e:
                print(f"Warning: Failed to delete temporary file {temp_path}: {e}")
