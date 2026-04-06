# 🤖 AI Resume Parser

Production-ready AI-powered resume parsing service using FastAPI and OpenAI.

## ✨ Features

✅ **PDF Parsing** - Extract text from PDF resumes
✅ **AI Analysis** - Use OpenAI to parse resume data
✅ **Structure Scoring** - Rate resume quality 0-100
✅ **Recommendations** - Get suggestions to improve resume
✅ **Batch Processing** - Analyze multiple resumes at once
✅ **RESTful API** - FastAPI with automatic docs

## 🛠 Tech Stack

- Python 3.10+
- FastAPI + Uvicorn
- OpenAI API
- PyPDF2

## 🚀 Getting Started

```bash
pip install -r requirements.txt
python main.py
```

Server runs on `http://localhost:8000`

## 📡 API Endpoints

### Parse Single Resume
**POST** `/api/parse-resume`

Upload PDF resume and get AI-parsed data with score and recommendations.

### Batch Analysis
**POST** `/api/batch-analyze`

Upload multiple PDFs for batch analysis.

### API Docs
Open `http://localhost:8000/docs` for interactive API documentation.

## 📊 Response Example

```json
{
  "parsed_data": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "skills": ["Python", "FastAPI", "AI/ML"],
    "experience": ["Senior Engineer at TechCorp"],
    "education": ["B.S. Computer Science"]
  },
  "score": 85,
  "recommendations": [
    "Add quantifiable achievements",
    "Include more technical depth",
    "Format dates consistently"
  ]
}
```

## 🔧 Configuration

Update `.env`:
```
OPENAI_API_KEY=sk_your_key_here
```

## 👨‍💻 Author
Karan Brahmaxatriya
