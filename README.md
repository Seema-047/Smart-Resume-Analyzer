# Smart Resume Analyzer

A Flask-based web application that analyzes uploaded resumes for structure, ATS readiness, role-based keywords, missing skills, and improvement suggestions.

## Features
- Upload resumes in PDF, DOCX, or TXT format
- Extract resume text automatically
- Generate a resume score out of 100
- Check ATS-style compatibility
- Match keywords for target roles such as Data Analyst, Web Developer, AI Engineer, and Cloud Engineer
- Provide improvement suggestions and feedback

## Project Structure
- app.py - Main Flask application
- templates/ - HTML files for the landing page and results page
- static/ - CSS styles
- utils/ - Resume parsing utilities
- tests/ - Unit tests for scoring and parsing

## Setup
1. Open the project folder
2. Create and activate a virtual environment

Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your browser at:
```text
http://127.0.0.1:5000
```

## Tech Stack
- Python
- Flask
- HTML/CSS
- PyPDF2
- python-docx
- python-dotenv

## Example Use
- Upload a resume file
- Choose a target role
- Click Analyze Resume
- Review the score, ATS-style feedback, missing skills, and suggestions

## Testing
Run tests with:
```bash
python -m unittest discover -s tests -v
```
