from PyPDF2 import PdfReader
import docx


def extract_text_from_file(path: str) -> str:
    ext = path.rsplit('.', 1)[-1].lower()
    if ext == 'pdf':
        return extract_pdf(path)
    if ext == 'docx':
        return extract_docx(path)
    if ext == 'txt':
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception:
            return ''
    return ''


def extract_pdf(path: str) -> str:
    text = ''
    try:
        reader = PdfReader(path)
        for p in reader.pages:
            page_text = p.extract_text()
            if page_text:
                text += page_text + '\n'
    except Exception:
        pass
    return text


def extract_docx(path: str) -> str:
    try:
        doc = docx.Document(path)
        return '\n'.join(p.text for p in doc.paragraphs)
    except Exception:
        return ''
