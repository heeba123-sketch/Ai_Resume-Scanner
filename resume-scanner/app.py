import os
import json
import requests
from flask import Flask, render_template, request, jsonify
import pdfplumber
from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY')
csrf = CSRFProtect(app)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files or 'job_description' not in request.form:
        return jsonify({"error": "Missing resume or job description"}), 400
        
    resume_file = request.files['resume']
    job_description = request.form['job_description']
    
    if resume_file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    try:
        # Extract text from PDF
        resume_text = ""
        with pdfplumber.open(resume_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    resume_text += page_text + "\n"
                
        # Call Gemini API via REST
        prompt = f"""
        You are an expert Career Coach and AI-powered Recruitment Analyst. I will provide you with a "Resume" and a "Job Description." Your task is to analyze the compatibility between them with precision.

        Please provide the analysis strictly as a JSON object with the following keys:
        - "match_score": an integer representing the percentage (e.g., 75) indicating the level of compatibility.
        - "evaluation": a concise string summarizing the overall fit.
        - "strengths": a list of strings detailing specific strengths found in the resume that align with the job description.
        - "weaknesses": a list of strings detailing required skills mentioned in the job description that are absent or poorly represented in the resume.
        - "advice": a list of strings containing 3 concrete, actionable tips on how to modify the resume to increase the match score significantly.

        Resume:
        {resume_text}

        Job Description:
        {job_description}
        """
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key={GEMINI_API_KEY}"
        headers = {'Content-Type': 'application/json'}
        payload = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        data = response.json()
        
        # Parse the text response from Gemini
        try:
            text = data['candidates'][0]['content']['parts'][0]['text'].strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
                
            result = json.loads(text)
            return jsonify(result)
        except Exception as e:
            return jsonify({"error": f"Failed to parse Gemini response: {str(e)}", "raw": data}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Security: debug mode disabled in production; use DEBUG env variable to enable locally
    debug_mode = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug_mode)
