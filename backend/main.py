import logging
from fastapi import HTTPException
from schemas import ReviewRequest, ReviewResult
from reviewer import review_code
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from schemas import ReviewRequest, ReviewResponse
from linters import analyze
app = FastAPI(title="CodeLens AI", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "CodeLens AI backend is running"}

@app.get("/health")
def health():
    return {"status": "ok"}
@app.post("/review", response_model=ReviewResponse)
def review(req: ReviewRequest):
    findings = analyze(req.code, req.language)
    try:
        result = review_code(req.code, req.language, findings)
    except Exception:
        logging.exception("LLM call failed")
        raise HTTPException(status_code=502, detail="Review service failed. Try again.")
    if result is None:
        raise HTTPException(status_code=502, detail="Could not parse the review.")
    return ReviewResponse(**result.model_dump(), linter_findings=findings)