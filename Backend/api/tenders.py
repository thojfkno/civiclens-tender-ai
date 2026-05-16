"""
tenders.py  -  All tender-related API endpoints
"""
from fastapi import APIRouter, HTTPException, Query
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ml'))
from predict import get_all_tenders, get_flagged_tenders, get_explanation, get_stats

router = APIRouter()

@router.get("/")
def list_tenders(
    risk_level: str = Query(None, description="Filter: Safe | Suspicious | High Risk"),
    department: str = Query(None),
    state: str = Query(None)
):
    """Return all tenders with anomaly scores. Optional filters."""
    tenders = get_all_tenders()
    if risk_level:
        tenders = [t for t in tenders if t["risk_level"] == risk_level]
    if department:
        tenders = [t for t in tenders if department.lower() in t["department"].lower()]
    if state:
        tenders = [t for t in tenders if state.lower() in t["state"].lower()]
    return {"count": len(tenders), "tenders": tenders}

@router.get("/flagged")
def flagged_tenders(threshold: float = Query(0.65, ge=0.0, le=1.0)):
    """Return only high-risk tenders above the threshold score."""
    tenders = get_flagged_tenders(threshold)
    return {"count": len(tenders), "threshold": threshold, "tenders": tenders}

@router.get("/stats")
def tender_stats():
    """Dashboard summary statistics."""
    return get_stats()

@router.get("/{tender_id}/explain")
def explain_tender(tender_id: str):
    """Return SHAP explanation for why a specific tender was flagged."""
    result = get_explanation(tender_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Tender {tender_id} not found")
    return result
