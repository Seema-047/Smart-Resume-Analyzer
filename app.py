import os
import re
from dotenv import load_dotenv
from flask import Flask, request, render_template, redirect, url_for
from werkzeug.utils import secure_filename
from utils.db import get_recent_analyses, init_db, save_analysis
from utils.parser import extract_text_from_file

# load environment variables from .env if present
load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
init_db()

ALLOWED_EXT = {'pdf', 'docx', 'txt'}
ROLE_KEYWORDS = {
    'General': ['python', 'sql', 'communication', 'projects', 'experience'],
    'Data Analyst': ['sql', 'python', 'excel', 'dashboard', 'statistics', 'power bi', 'tableau'],
    'Web Developer': ['html', 'css', 'javascript', 'react', 'flask', 'api', 'git'],
    'AI Engineer': ['python', 'machine learning', 'deep learning', 'pytorch', 'tensorflow', 'nlp', 'deployment'],
    'Cloud Engineer': ['aws', 'azure', 'docker', 'kubernetes', 'linux', 'terraform', 'ci/cd'],
}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT


@app.route('/')
def index():
    history = get_recent_analyses(limit=8)
    return render_template('index.html', history=history)


@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return redirect(url_for('index'))
    file = request.files['resume']
    if file.filename == '' or not allowed_file(file.filename):
        return render_template('index.html', error='Please upload a PDF, DOCX or TXT file')
    filename = secure_filename(file.filename)
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(path)
    text = extract_text_from_file(path)
    role = request.form.get('role', 'General')
    analysis = analyze_resume_text(text, role=role)
    feedback = get_ai_feedback(text, role=role)
    save_analysis(
        filename=filename,
        role=role,
        score=analysis['score'],
        ats_score=analysis['ats_score'],
        feedback=feedback,
        extracted_text=text,
    )
    return render_template(
        'result.html',
        feedback=feedback,
        text=text,
        analysis=analysis,
        role=role,
    )


def score_resume_text(resume_text: str) -> tuple[int, dict]:
    text = (resume_text or '').strip()
    words = re.findall(r"\b[\w#./-]+\b", text)
    lower = text.lower()
    bullets = text.count('- ') + text.count('* ') + text.count('• ')
    section_terms = [
        'experience', 'education', 'skills', 'projects', 'summary',
        'certifications', 'achievements', 'publications', 'volunteer',
    ]
    sections = sum(1 for term in section_terms if term in lower)
    contact = any(token in lower for token in ['@', 'phone', 'tel', 'linkedin', 'github', 'email'])

    score = 40
    score += min(len(words) // 30, 20)
    score += min(sections * 7, 28)
    score += 10 if contact else 0
    score += min(bullets, 10)
    if len(words) < 180:
        score -= 8
    if len(words) > 1200:
        score -= 5
    score = max(0, min(100, score))

    metrics = {
        'word_count': len(words),
        'section_matches': sections,
        'contact_info': contact,
        'bullet_count': bullets,
        'raw_score': score,
    }
    return score, metrics


def analyze_resume_text(resume_text: str, role: str = 'General') -> dict:
    score, metrics = score_resume_text(resume_text)
    text = (resume_text or '').strip()
    lower = text.lower()
    role_keywords = ROLE_KEYWORDS.get(role, ROLE_KEYWORDS['General'])
    found_keywords = [keyword for keyword in role_keywords if keyword.lower() in lower]
    missing_skills = [keyword for keyword in role_keywords if keyword.lower() not in lower]

    ats_score = 40
    ats_score += min(len(found_keywords) * 8, 30)
    ats_score += 10 if metrics['contact_info'] else 0
    ats_score += 5 if metrics['section_matches'] >= 3 else 0
    ats_score += 5 if metrics['word_count'] > 180 else 0
    ats_score = max(0, min(100, ats_score))

    overall_score = round((score * 0.7) + (ats_score * 0.3))
    strengths = []
    if metrics['contact_info']:
        strengths.append('Contact information is present.')
    if metrics['section_matches'] >= 3:
        strengths.append('The resume includes multiple clearly labeled sections.')
    if found_keywords:
        strengths.append('Matched role keywords: ' + ', '.join(found_keywords[:4]))

    weaknesses = []
    if missing_skills:
        weaknesses.append('Missing important role keywords: ' + ', '.join(missing_skills[:4]))
    if metrics['bullet_count'] < 3:
        weaknesses.append('Achievement bullets are sparse.')
    if metrics['word_count'] < 180:
        weaknesses.append('The resume could be made more detailed with more project or work experience evidence.')

    suggestions = []
    if not metrics['contact_info']:
        suggestions.append('Add clear contact details, including email, phone, and LinkedIn.')
    if metrics['section_matches'] < 3:
        suggestions.append('Add dedicated sections for Experience, Education, Skills, and Projects.')
    if missing_skills:
        suggestions.append('Include the missing keywords: ' + ', '.join(missing_skills[:4]))
    if metrics['bullet_count'] < 3:
        suggestions.append('Use bullet points to describe accomplishments and measurable impact.')
    if metrics['word_count'] < 180:
        suggestions.append('Expand the resume with more specific project and internship details.')
    if not suggestions:
        suggestions.append('Your resume already looks strong. Keep it concise and quantify achievements whenever possible.')

    return {
        'score': overall_score,
        'ats_score': ats_score,
        'role': role,
        'metrics': metrics,
        'found_keywords': found_keywords,
        'missing_skills': missing_skills[:6],
        'strengths': strengths,
        'weaknesses': weaknesses,
        'suggestions': suggestions,
    }


def build_feedback_text(analysis: dict) -> str:
    lines = [
        'Summary',
        f"- Overall score: {analysis['score']}/100",
        f"- ATS compatibility: {analysis['ats_score']}/100",
        f"- Target role: {analysis['role']}",
        '',
        'Strengths',
    ]
    lines.extend(f"- {item}" for item in analysis['strengths'])
    lines.extend(['', 'Weaknesses'])
    lines.extend(f"- {item}" for item in analysis['weaknesses'])
    lines.extend(['', 'Suggestions for improvement'])
    lines.extend(f"- {item}" for item in analysis['suggestions'])
    return '\n'.join(lines)


def get_ai_feedback(resume_text: str, role: str = 'General') -> str:
    analysis = analyze_resume_text(resume_text, role=role)
    fallback = build_feedback_text(analysis)
    if not (resume_text or '').strip():
        return 'No resume text could be extracted. Please upload a clearer file.'

    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        return fallback

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        snippet = (resume_text or '')[:4000]
        prompt = (
            'You are an expert career coach and resume reviewer. '
            'Provide concise, actionable feedback in sections: Summary, Strengths, Weaknesses, Suggestions for improvement, and Suggested role/keywords. '
            f'Role target: {role}. Resume text:\n{snippet}'
        )
        response = client.chat.completions.create(
            model='gpt-4o-mini',
            messages=[
                {'role': 'system', 'content': 'You are an expert career coach.'},
                {'role': 'user', 'content': prompt},
            ],
            max_tokens=700,
            temperature=0.2,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        return fallback + f'\n\nFallback note: AI service unavailable ({exc})'


if __name__ == '__main__':
    app.run(debug=True)
