from flask import Flask, render_template, request, jsonify
import os
from utils.analyzer import analyze_resume

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        resume_text = ""
        
        # Handle PDF upload
        if 'resume_file' in request.files:
            file = request.files['resume_file']
            if file.filename.endswith('.pdf'):
                import PyPDF2
                import io
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(file.read()))
                for page in pdf_reader.pages:
                    resume_text += page.extract_text()
            elif file.filename.endswith('.txt'):
                resume_text = file.read().decode('utf-8')
        
        # Handle text input
        if not resume_text:
            resume_text = request.form.get('resume_text', '')
        
        job_description = request.form.get('job_description', '')
        
        if not resume_text or not job_description:
            return jsonify({'error': 'Both resume and job description are required'}), 400
        
        result = analyze_resume(resume_text, job_description)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
