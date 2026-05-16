from fastapi import APIRouter, UploadFile, File, HTTPException
import pdfplumber, io, re

router = APIRouter()

def extract_text(file_bytes: bytes, filename: str) -> str:
    if filename.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    elif filename.endswith(".txt"):
        return file_bytes.decode("utf-8", errors="ignore")
    else:
        raise HTTPException(status_code=400, detail="Only PDF or TXT files supported")

def analyze_text(text: str) -> dict:
    text_lower = text.lower()
    flags = []

    if re.search(r"single\s*bid|one\s*bidder|sole\s*bidder", text_lower):
        flags.append({"flag": "Single Bidder", "severity": "High", "detail": "Only one bidder found in document"})
    if re.search(r"short[\s-]?notice|urgent|emergency\s*procurement", text_lower):
        flags.append({"flag": "Short Notice Period", "severity": "High", "detail": "Urgent/emergency procurement detected"})
    if re.search(r"negotiat|direct\s*award|without\s*tender", text_lower):
        flags.append({"flag": "Direct Award", "severity": "High", "detail": "Possible direct award without competitive bidding"})
    if re.search(r"extend|amendment|revised|modification", text_lower):
        flags.append({"flag": "Multiple Amendments", "severity": "Medium", "detail": "Document contains amendments or extensions"})
    if re.search(r"splitt?ing|divided\s*into|split\s*tender", text_lower):
        flags.append({"flag": "Tender Splitting", "severity": "High", "detail": "Possible splitting to avoid approval threshold"})

    score = min(len(flags) * 0.25, 1.0)
    risk = "High Risk" if score >= 0.5 else ("Suspicious" if score >= 0.25 else "Safe")

    return {
        "risk_score": round(score, 2),
        "risk_level": risk,
        "flags_found": len(flags),
        "flags": flags,
        "word_count": len(text.split()),
        "preview": text[:500]
    }

@router.post("/upload/analyze")
async def analyze_document(file: UploadFile = File(...)):
    contents = await file.read()
    text = extract_text(contents, file.filename)
    result = analyze_text(text)
    return {"filename": file.filename, **result}