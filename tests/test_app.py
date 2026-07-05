import os
import tempfile
import unittest

from app import analyze_resume_text, score_resume_text
from utils.parser import extract_text_from_file
from utils.db import get_recent_analyses, init_db, save_analysis


class ResumeAnalyzerTests(unittest.TestCase):
    def test_score_resume_text_returns_valid_metrics(self):
        score, metrics = score_resume_text(
            "John Doe\nEmail: john@example.com\nExperience\n- Developed features\nEducation\n- BSc"
        )
        self.assertIsInstance(score, int)
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)
        self.assertTrue(metrics['contact_info'])
        self.assertGreaterEqual(metrics['word_count'], 5)

    def test_extract_text_from_txt_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, 'sample.txt')
            with open(path, 'w', encoding='utf-8') as f:
                f.write('Hello world')
            self.assertEqual(extract_text_from_file(path), 'Hello world')

    def test_analyze_resume_text_returns_ats_metrics(self):
        analysis = analyze_resume_text(
            "John Doe\nEmail: john@example.com\nExperience\n- Built Python dashboards\nSkills\n- Python, SQL\n",
            role="Data Analyst",
        )
        self.assertIn('score', analysis)
        self.assertIn('ats_score', analysis)
        self.assertIn('missing_skills', analysis)
        self.assertIn('suggestions', analysis)
        self.assertGreaterEqual(analysis['ats_score'], 0)
        self.assertLessEqual(analysis['ats_score'], 100)
        self.assertTrue(isinstance(analysis['missing_skills'], list))
        self.assertTrue(isinstance(analysis['suggestions'], list))

    def test_database_can_store_and_fetch_analysis(self):
        init_db()
        save_analysis(
            filename='sample.pdf',
            role='Web Developer',
            score=88,
            ats_score=85,
            feedback='Great job',
            extracted_text='Python, React, Flask',
        )
        history = get_recent_analyses(limit=5)
        self.assertTrue(any(entry['filename'] == 'sample.pdf' for entry in history))


if __name__ == '__main__':
    unittest.main()
