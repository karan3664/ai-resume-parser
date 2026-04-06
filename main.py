from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import PyPDF2
import openai
import json
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI(title="AI Resume Parser", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OpenAI setup
openai.api_key = os.getenv("OPENAI_API_KEY")

# Pydantic models
class ResumeData(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    experience: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    education: Optional[List[str]] = None
    summary: Optional[str] = None

class AnalysisResult(BaseModel):
    parsed_data: ResumeData
    score: float
    recommendations: List[str]

# Extract text from PDF
def extract_text_from_pdf(file_content: bytes) -> str:
    try:
        pdf_reader = PyPDF2.PdfReader(file_content)
        text = ""
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text += page.extract_text()
        return text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse PDF: {str(e)}")

# Parse resume with AI
async def parse_resume_with_ai(resume_text: str) -> AnalysisResult:
    try:
        # Create prompt for Claude/GPT
        prompt = f"""Analyze this resume and extract:
        1. Full name
        2. Email
        3. Phone
        4. Professional experience (list each role)
        5. Skills (list all skills)
        6. Education
        7. Professional summary
        
        Also provide:
        - A score from 0-100 for how well-structured the resume is
        - Top 3 recommendations to improve it
        
        Resume text:
        {resume_text}
        
        Return as JSON with keys: name, email, phone, experience, skills, education, summary, score, recommendations
        """
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1000
        )
        
        result_text = response.choices[0].message.content
        result_json = json.loads(result_text)
        
        parsed_data = ResumeData(
            name=result_json.get("name"),
            email=result_json.get("email"),
            phone=result_json.get("phone"),
            experience=result_json.get("experience"),
            skills=result_json.get("skills"),
            education=result_json.get("education"),
            summary=result_json.get("summary")
        )
        
        return AnalysisResult(
            parsed_data=parsed_data,
            score=result_json.get("score", 0),
            recommendations=result_json.get("recommendations", [])
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI parsing failed: {str(e)}")

# Upload and parse resume
@app.post("/api/parse-resume", response_model=AnalysisResult)
async def parse_resume(file: UploadFile = File(...)):
    """Parse resume PDF and extract information using AI"""
    
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    file_content = await file.read()
    resume_text = extract_text_from_pdf(file_content)
    
    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")
    
    result = await parse_resume_with_ai(resume_text)
    return result

# Bulk resume analysis
@app.post("/api/batch-analyze")
async def batch_analyze(files: List[UploadFile] = File(...)):
    """Analyze multiple resumes and return analysis for each"""
    results = []
    
    for file in files:
        try:
            file_content = await file.read()
            resume_text = extract_text_from_pdf(file_content)
            result = await parse_resume_with_ai(resume_text)
            results.append({
                "filename": file.filename,
                "analysis": result
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "error": str(e)
            })
    
    return results

# Health check
@app.get("/health")
async def health():
    return {"status": "ok", "service": "AI Resume Parser"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
