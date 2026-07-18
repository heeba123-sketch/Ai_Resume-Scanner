import pytest
import json
import io
from unittest.mock import patch, MagicMock
from app import app


@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        yield client


def test_index_returns_200(client):
    """Test that the home page loads successfully."""
    response = client.get('/')
    assert response.status_code == 200


def test_analyze_missing_resume(client):
    """Test that /analyze returns 400 when no resume is provided."""
    response = client.post('/analyze', data={
        'job_description': 'We need a Python developer.'
    })
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data


def test_analyze_missing_job_description(client):
    """Test that /analyze returns 400 when no job description is provided."""
    dummy_pdf = io.BytesIO(b'%PDF-1.4 fake pdf content')
    dummy_pdf.name = 'resume.pdf'
    response = client.post('/analyze', data={
        'resume': (dummy_pdf, 'resume.pdf')
    })
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data


def test_analyze_empty_filename(client):
    """Test that /analyze returns 400 when file has no name."""
    response = client.post('/analyze', data={
        'resume': (io.BytesIO(b''), ''),
        'job_description': 'We need a Python developer.'
    })
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data


@patch('app.requests.post')
@patch('app.pdfplumber.open')
def test_analyze_success(mock_pdf, mock_post, client):
    """Test that /analyze returns structured results on a valid request."""
    # Mock PDF extraction
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Experienced Python developer with Flask skills."
    mock_pdf.return_value.__enter__ = MagicMock(return_value=MagicMock(pages=[mock_page]))
    mock_pdf.return_value.__exit__ = MagicMock(return_value=False)

    # Mock Gemini API response
    mock_gemini_response = {
        "candidates": [{
            "content": {
                "parts": [{
                    "text": json.dumps({
                        "match_score": 85,
                        "evaluation": "Strong match for the role.",
                        "strengths": ["Python", "Flask"],
                        "weaknesses": ["Docker"],
                        "advice": ["Add Docker to your resume."]
                    })
                }]
            }
        }]
    }
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = mock_gemini_response
    mock_post.return_value.raise_for_status = MagicMock()

    dummy_pdf = io.BytesIO(b'%PDF-1.4 fake content')
    response = client.post('/analyze', data={
        'resume': (dummy_pdf, 'resume.pdf'),
        'job_description': 'We need a Python and Flask developer.'
    }, content_type='multipart/form-data')

    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'match_score' in data
    assert 'evaluation' in data
    assert 'strengths' in data
    assert 'weaknesses' in data
    assert 'advice' in data
